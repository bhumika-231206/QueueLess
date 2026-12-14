"""SQLite operational repository with explicit migrations and short transactions."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from queueless.domain.enums import SourceType
from queueless.domain.operational import OperationalLocation, QueueSnapshot

MIGRATIONS = Path(__file__).with_name("migrations")
SCHEMA_VERSION = 1


class StorageUnavailableError(RuntimeError):
    """The configured database cannot be used safely."""


class DuplicateRecordError(ValueError):
    """An immutable record identifier already exists."""


class UnknownLocationError(ValueError):
    """A referenced location does not exist."""


class InactiveLocationError(ValueError):
    """An inactive location cannot accept measurements."""


class InvalidSnapshotError(ValueError):
    """Snapshot conflicts with configured capacity or provenance."""


def _timestamp(value: datetime) -> str:
    return value.isoformat(timespec="microseconds").replace("+00:00", "Z")


def _datetime(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _location(row: sqlite3.Row) -> OperationalLocation:
    return OperationalLocation(
        location_id=row["location_id"],
        display_name=row["display_name"],
        timezone_label=row["timezone_label"],
        configured_counters=row["configured_counters"],
        is_active=bool(row["is_active"]),
        created_at=_datetime(row["created_at"]),
        location_kind=row["location_kind"],
    )


def _snapshot(row: sqlite3.Row) -> QueueSnapshot:
    result = QueueSnapshot(
        observation_id=row["observation_id"],
        location_id=row["location_id"],
        measured_at=_datetime(row["measured_at"]),
        ingested_at=_datetime(row["ingested_at"]),
        queue_length=row["queue_length"],
        operational_counters=row["operational_counters"],
        busy_counters=row["busy_counters"],
        source_type=SourceType(row["source_type"]),
        provenance_ref=row["provenance_ref"],
        measurement_method=row["measurement_method"],
    )
    if result.measurement_status != row["measurement_status"]:
        raise StorageUnavailableError("stored measurement status inconsistent")
    return result


class SQLiteOperationalRepository:
    def __init__(self, path: Path):
        self.path = Path(path).resolve()

    @contextmanager
    def _connection(
        self, *, write: bool = False, create: bool = False
    ) -> Iterator[sqlite3.Connection]:
        mode = "rwc" if create else ("rw" if write else "ro")
        try:
            connection = sqlite3.connect(
                f"{self.path.as_uri()}?mode={mode}",
                uri=True,
                timeout=5,
                isolation_level=None,
            )
        except sqlite3.Error as exc:
            raise StorageUnavailableError("database unavailable") from exc
        connection.row_factory = sqlite3.Row
        try:
            connection.execute("PRAGMA foreign_keys = ON")
            connection.execute("PRAGMA busy_timeout = 5000")
            if write:
                connection.execute("BEGIN IMMEDIATE")
            yield connection
            if write:
                connection.commit()
        except Exception:
            if write:
                connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        """Explicit opt-in migration; normal API startup never creates a file."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with self._connection(create=True) as connection:
                user_version = connection.execute("PRAGMA user_version").fetchone()[0]
                if user_version > SCHEMA_VERSION:
                    raise StorageUnavailableError(
                        "database schema newer than application"
                    )
                connection.execute(
                    "CREATE TABLE IF NOT EXISTS schema_migrations "
                    "(version INTEGER PRIMARY KEY, applied_at TEXT NOT NULL)"
                )
                applied = {
                    row[0]
                    for row in connection.execute(
                        "SELECT version FROM schema_migrations"
                    )
                }
                if any(version > SCHEMA_VERSION for version in applied):
                    raise StorageUnavailableError(
                        "database schema newer than application"
                    )
                files = sorted(MIGRATIONS.glob("[0-9][0-9][0-9]_*.sql"))
                versions = [int(path.name[:3]) for path in files]
                if versions != list(range(1, SCHEMA_VERSION + 1)):
                    raise StorageUnavailableError("migration files incomplete")
                for migration in files:
                    version = int(migration.name[:3])
                    if version in applied:
                        continue
                    sql = migration.read_text(encoding="utf-8")
                    # executescript commits any pending transaction first; put BEGIN
                    # inside the script so DDL and migration receipt are atomic.
                    script = (
                        "BEGIN IMMEDIATE;\n"
                        + sql
                        + "\nINSERT INTO schema_migrations(version, applied_at) VALUES "
                        + f"({version}, strftime('%Y-%m-%dT%H:%M:%fZ','now'));\n"
                        + f"PRAGMA user_version = {version};\nCOMMIT;"
                    )
                    try:
                        connection.executescript(script)
                    except sqlite3.Error:
                        connection.rollback()
                        raise
        except sqlite3.Error as exc:
            raise StorageUnavailableError("database migration failed") from exc

    def is_ready(self) -> bool:
        if not self.path.is_file():
            return False
        try:
            with self._connection(write=True) as connection:
                version = connection.execute("PRAGMA user_version").fetchone()[0]
                if version != SCHEMA_VERSION:
                    return False
                receipt = connection.execute(
                    "SELECT version FROM schema_migrations ORDER BY version DESC LIMIT 1"
                ).fetchone()
                if receipt is None or receipt[0] != SCHEMA_VERSION:
                    return False
                connection.execute("SELECT 1 FROM locations LIMIT 1").fetchone()
                connection.execute("SELECT 1 FROM queue_snapshots LIMIT 1").fetchone()
                return connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        except (sqlite3.Error, StorageUnavailableError):
            return False

    def add_location(self, location: OperationalLocation) -> None:
        try:
            with self._connection(write=True) as connection:
                connection.execute(
                    "INSERT INTO locations(location_id, display_name, timezone_label, "
                    "configured_counters, is_active, location_kind, created_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (
                        location.location_id,
                        location.display_name,
                        location.timezone_label,
                        location.configured_counters,
                        int(location.is_active),
                        location.location_kind,
                        _timestamp(location.created_at),
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise DuplicateRecordError("location identifier already exists") from exc
        except sqlite3.Error as exc:
            raise StorageUnavailableError("database unavailable") from exc

    def get_location(self, location_id: str) -> OperationalLocation | None:
        try:
            with self._connection() as connection:
                row = connection.execute(
                    "SELECT * FROM locations WHERE location_id = ?", (location_id,)
                ).fetchone()
            return _location(row) if row is not None else None
        except sqlite3.Error as exc:
            raise StorageUnavailableError("database unavailable") from exc

    def list_locations(self) -> list[OperationalLocation]:
        try:
            with self._connection() as connection:
                rows = connection.execute(
                    "SELECT * FROM locations ORDER BY location_id"
                ).fetchall()
            return [_location(row) for row in rows]
        except sqlite3.Error as exc:
            raise StorageUnavailableError("database unavailable") from exc

    def set_location_active(self, location_id: str, active: bool) -> None:
        if type(active) is not bool:
            raise ValueError("active must be boolean")
        try:
            with self._connection(write=True) as connection:
                cursor = connection.execute(
                    "UPDATE locations SET is_active = ? WHERE location_id = ?",
                    (int(active), location_id),
                )
                if cursor.rowcount == 0:
                    raise UnknownLocationError("unknown location")
        except sqlite3.Error as exc:
            raise StorageUnavailableError("database unavailable") from exc

    def add_snapshot(self, snapshot: QueueSnapshot) -> None:
        try:
            with self._connection(write=True) as connection:
                exists = connection.execute(
                    "SELECT 1 FROM queue_snapshots WHERE observation_id = ?",
                    (snapshot.observation_id,),
                ).fetchone()
                if exists:
                    raise DuplicateRecordError("observation identifier already exists")
                location = connection.execute(
                    "SELECT configured_counters, is_active, location_kind FROM locations "
                    "WHERE location_id = ?",
                    (snapshot.location_id,),
                ).fetchone()
                if location is None:
                    raise UnknownLocationError("unknown location")
                if not location["is_active"]:
                    raise InactiveLocationError("inactive location")
                if (
                    snapshot.operational_counters is not None
                    and snapshot.operational_counters > location["configured_counters"]
                ):
                    raise InvalidSnapshotError("operational counters exceed configured")
                expected_kind = (
                    "synthetic_demo"
                    if snapshot.source_type is SourceType.SYNTHETIC
                    else "operational"
                )
                if location["location_kind"] != expected_kind:
                    raise InvalidSnapshotError("source and location kind disagree")
                connection.execute(
                    "INSERT INTO queue_snapshots(observation_id, location_id, "
                    "measured_at, ingested_at, queue_length, operational_counters, "
                    "busy_counters, source_type, provenance_ref, measurement_method, "
                    "measurement_status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        snapshot.observation_id,
                        snapshot.location_id,
                        _timestamp(snapshot.measured_at),
                        _timestamp(snapshot.ingested_at),
                        snapshot.queue_length,
                        snapshot.operational_counters,
                        snapshot.busy_counters,
                        snapshot.source_type.value,
                        snapshot.provenance_ref,
                        snapshot.measurement_method,
                        snapshot.measurement_status,
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise DuplicateRecordError("observation identifier already exists") from exc
        except sqlite3.Error as exc:
            raise StorageUnavailableError("database unavailable") from exc

    def latest_snapshot(self, location_id: str) -> QueueSnapshot | None:
        try:
            with self._connection() as connection:
                row = connection.execute(
                    "SELECT * FROM queue_snapshots WHERE location_id = ? "
                    "ORDER BY measured_at DESC, observation_id DESC LIMIT 1",
                    (location_id,),
                ).fetchone()
            return _snapshot(row) if row is not None else None
        except sqlite3.Error as exc:
            raise StorageUnavailableError("database unavailable") from exc

    def snapshots_between(
        self,
        location_id: str,
        source: SourceType,
        start: datetime,
        end: datetime,
        limit: int,
    ) -> list[QueueSnapshot]:
        if type(limit) is not int or limit < 1:
            raise ValueError("invalid query limit")
        try:
            with self._connection() as connection:
                rows = connection.execute(
                    "SELECT * FROM queue_snapshots WHERE location_id = ? "
                    "AND source_type = ? AND measured_at >= ? AND measured_at < ? "
                    "ORDER BY measured_at, observation_id LIMIT ?",
                    (
                        location_id,
                        source.value,
                        _timestamp(start),
                        _timestamp(end),
                        limit,
                    ),
                ).fetchall()
            return [_snapshot(row) for row in rows]
        except sqlite3.Error as exc:
            raise StorageUnavailableError("database unavailable") from exc

    def seed_demo(
        self, location: OperationalLocation, snapshots: tuple[QueueSnapshot, ...]
    ) -> None:
        """Atomically publish a fixed synthetic demo, never during API startup."""
        if location.location_kind != "synthetic_demo" or not snapshots:
            raise InvalidSnapshotError("synthetic demo location and snapshots required")
        for snapshot in snapshots:
            if (
                snapshot.location_id != location.location_id
                or snapshot.source_type is not SourceType.SYNTHETIC
                or snapshot.operational_counters is not None
                and snapshot.operational_counters > location.configured_counters
            ):
                raise InvalidSnapshotError("invalid synthetic demo snapshot")
        try:
            with self._connection(write=True) as connection:
                connection.execute(
                    "INSERT INTO locations(location_id, display_name, timezone_label, "
                    "configured_counters, is_active, location_kind, created_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (
                        location.location_id,
                        location.display_name,
                        location.timezone_label,
                        location.configured_counters,
                        int(location.is_active),
                        location.location_kind,
                        _timestamp(location.created_at),
                    ),
                )
                for snapshot in snapshots:
                    connection.execute(
                        "INSERT INTO queue_snapshots(observation_id, location_id, "
                        "measured_at, ingested_at, queue_length, operational_counters, "
                        "busy_counters, source_type, provenance_ref, measurement_method, "
                        "measurement_status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (
                            snapshot.observation_id,
                            snapshot.location_id,
                            _timestamp(snapshot.measured_at),
                            _timestamp(snapshot.ingested_at),
                            snapshot.queue_length,
                            snapshot.operational_counters,
                            snapshot.busy_counters,
                            snapshot.source_type.value,
                            snapshot.provenance_ref,
                            snapshot.measurement_method,
                            snapshot.measurement_status,
                        ),
                    )
        except sqlite3.IntegrityError as exc:
            raise DuplicateRecordError("synthetic demo already exists") from exc
        except sqlite3.Error as exc:
            raise StorageUnavailableError("database unavailable") from exc
