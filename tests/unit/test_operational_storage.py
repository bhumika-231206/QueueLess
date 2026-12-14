"""SQLite operational data tests; no research dataset or personal records."""

import sqlite3
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from queueless.api.app import create_app
from queueless.api.settings import Settings
from queueless.domain.enums import SourceType
from queueless.domain.operational import OperationalLocation, QueueSnapshot
from queueless.services.queue_status import QueueStatusService
from queueless.storage.__main__ import demo_records
from queueless.storage.sqlite import (
    DuplicateRecordError,
    InactiveLocationError,
    InvalidSnapshotError,
    SQLiteOperationalRepository,
    UnknownLocationError,
)

OBS_ID = "4e48bd54-4636-42a1-8580-ac9476c544d1"
PROVENANCE = "d72f96cf-b74f-4d23-99b6-45a20b591971"
TOKEN = "only-for-controlled-local-tests-12345"


def _location(**changes) -> OperationalLocation:
    fields = {
        "location_id": "cafeteria",
        "display_name": "Campus Cafeteria",
        "timezone_label": "Asia/Kolkata",
        "configured_counters": 3,
        "is_active": True,
        "created_at": datetime(2026, 12, 14, 12, tzinfo=UTC),
    }
    return OperationalLocation(**(fields | changes))


def _snapshot(**changes) -> QueueSnapshot:
    fields = {
        "observation_id": OBS_ID,
        "location_id": "cafeteria",
        "measured_at": datetime(2026, 12, 14, 12, tzinfo=UTC),
        "ingested_at": datetime(2026, 12, 14, 12, 1, tzinfo=UTC),
        "queue_length": 4,
        "operational_counters": 3,
        "busy_counters": 2,
        "source_type": SourceType.REAL,
        "provenance_ref": PROVENANCE,
        "measurement_method": "manual_count",
    }
    return QueueSnapshot(**(fields | changes))


def _repo(tmp_path: Path) -> SQLiteOperationalRepository:
    repository = SQLiteOperationalRepository(tmp_path / "operational.sqlite3")
    repository.initialize()
    return repository


def test_explicit_schema_creation_migration_and_foreign_keys(tmp_path):
    repository = SQLiteOperationalRepository(tmp_path / "operational.sqlite3")
    assert not repository.path.exists()
    assert not repository.is_ready()
    assert not repository.path.exists()  # Readiness never creates the database.
    repository.initialize()
    repository.initialize()  # Versioned migration is idempotent.
    assert repository.is_ready()
    with repository._connection() as connection:
        assert connection.execute("PRAGMA user_version").fetchone()[0] == 1
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert (
            connection.execute("SELECT count(*) FROM schema_migrations").fetchone()[0]
            == 1
        )
        index_names = {
            row[1] for row in connection.execute("PRAGMA index_list(queue_snapshots)")
        }
        assert "idx_queue_snapshots_latest" in index_names
    with pytest.raises(sqlite3.IntegrityError):
        with repository._connection(write=True) as connection:
            connection.execute(
                "INSERT INTO queue_snapshots "
                "(observation_id, location_id, measured_at, ingested_at, source_type, "
                "provenance_ref, measurement_method, measurement_status) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    OBS_ID,
                    "unknown",
                    "2026-12-14T12:00:00.000000Z",
                    "2026-12-14T12:01:00.000000Z",
                    "real",
                    PROVENANCE,
                    "manual_count",
                    "unavailable",
                ),
            )


def test_location_crud_and_persistence_across_restarts(tmp_path):
    repository = _repo(tmp_path)
    location = _location()
    repository.add_location(location)
    assert repository.list_locations() == [location]
    reopened = SQLiteOperationalRepository(repository.path)
    assert reopened.get_location("cafeteria") == location
    reopened.set_location_active("cafeteria", False)
    assert repository.get_location("cafeteria").is_active is False
    with pytest.raises(DuplicateRecordError):
        repository.add_location(location)
    with pytest.raises(UnknownLocationError):
        repository.set_location_active("missing", True)


def test_snapshot_roundtrip_duplicate_capacity_and_provenance(tmp_path):
    repository = _repo(tmp_path)
    repository.add_location(_location())
    first = _snapshot()
    repository.add_snapshot(first)
    assert (
        SQLiteOperationalRepository(repository.path).latest_snapshot("cafeteria")
        == first
    )
    with pytest.raises(DuplicateRecordError):
        repository.add_snapshot(replace(first, queue_length=99))
    with pytest.raises(UnknownLocationError):
        repository.add_snapshot(
            replace(
                first,
                observation_id="5e48bd54-4636-42a1-8580-ac9476c544d1",
                location_id="missing",
            )
        )
    with pytest.raises(InvalidSnapshotError):
        repository.add_snapshot(
            replace(
                first,
                observation_id="6e48bd54-4636-42a1-8580-ac9476c544d1",
                operational_counters=4,
            )
        )
    with pytest.raises(InvalidSnapshotError):
        repository.add_snapshot(
            replace(
                first,
                observation_id="7e48bd54-4636-42a1-8580-ac9476c544d1",
                source_type=SourceType.SYNTHETIC,
                measurement_method="synthetic_demo",
            )
        )
    repository.set_location_active("cafeteria", False)
    with pytest.raises(InactiveLocationError):
        repository.add_snapshot(
            replace(first, observation_id="8e48bd54-4636-42a1-8580-ac9476c544d1")
        )


def test_out_of_order_ingestion_uses_measurement_time(tmp_path):
    repository = _repo(tmp_path)
    repository.add_location(_location())
    later = _snapshot()
    earlier = replace(
        later,
        observation_id="9e48bd54-4636-42a1-8580-ac9476c544d1",
        measured_at=later.measured_at - timedelta(minutes=5),
        ingested_at=later.ingested_at + timedelta(minutes=10),
        queue_length=99,
    )
    repository.add_snapshot(later)
    repository.add_snapshot(earlier)
    assert repository.latest_snapshot("cafeteria") == later


def test_transaction_rolls_back_on_constraint_failure(tmp_path):
    repository = _repo(tmp_path)
    with pytest.raises(sqlite3.IntegrityError):
        with repository._connection(write=True) as connection:
            connection.execute(
                "INSERT INTO locations VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    "temporary",
                    "Temporary",
                    "UTC",
                    1,
                    1,
                    "operational",
                    "2026-12-14T12:00:00.000000Z",
                ),
            )
            connection.execute(
                "INSERT INTO locations VALUES (?, ?, ?, ?, ?, ?, ?)",
                (
                    "invalid",
                    "Invalid",
                    "UTC",
                    -1,
                    1,
                    "operational",
                    "2026-12-14T12:00:00.000000Z",
                ),
            )
    assert repository.get_location("temporary") is None


@pytest.mark.parametrize(
    "change",
    [
        {"queue_length": -1},
        {"operational_counters": -1},
        {"busy_counters": 4},
        {"operational_counters": None, "busy_counters": 0},
        {"measured_at": datetime(2026, 12, 14, 12)},
        {"measured_at": datetime(2026, 12, 14, 12, 2, tzinfo=UTC)},
    ],
)
def test_snapshot_contract_rejects_invalid_state(change):
    with pytest.raises(ValueError):
        _snapshot(**change)


def test_freshness_missingness_and_synthetic_label(tmp_path):
    repository = _repo(tmp_path)
    location = _location()
    repository.add_location(location)
    now = datetime(2026, 12, 14, 12, 2, tzinfo=UTC)
    service = QueueStatusService(repository, freshness_seconds=300)
    assert service.for_location(location, now).freshness_status == "unavailable"
    repository.add_snapshot(_snapshot())
    assert service.for_location(location, now).freshness_status == "fresh"
    partial = _snapshot(
        observation_id="ae48bd54-4636-42a1-8580-ac9476c544d1",
        measured_at=now,
        ingested_at=now,
        busy_counters=None,
    )
    repository.add_snapshot(partial)
    status = service.for_location(location, now)
    assert status.freshness_status == "partial"
    assert status.missing_measurements == ("busy_counters",)
    assert status.measurement_age_seconds == 0
    assert (
        service.for_location(location, now + timedelta(minutes=6)).freshness_status
        == "stale"
    )
    demo_location, demo_snapshots = demo_records()
    repository.seed_demo(demo_location, demo_snapshots)
    demo_status = service.for_location(demo_location, now)
    assert demo_status.freshness_status == "synthetic_demo"
    assert demo_status.latest.source_type is SourceType.SYNTHETIC


def test_missing_queue_is_not_fresh_and_clock_skew_is_explicit(tmp_path):
    repository = _repo(tmp_path)
    location = _location()
    repository.add_location(location)
    snapshot = _snapshot(queue_length=None)
    repository.add_snapshot(snapshot)
    service = QueueStatusService(repository, freshness_seconds=300)
    assert (
        service.for_location(location, snapshot.ingested_at).freshness_status
        == "missing"
    )
    skew = service.for_location(location, snapshot.measured_at - timedelta(seconds=1))
    assert skew.freshness_status == "clock_skew"
    assert skew.measurement_age_seconds is None


def test_demo_seed_is_atomic_and_cannot_be_relabelled_real(tmp_path):
    repository = _repo(tmp_path)
    location, snapshots = demo_records()
    bad = replace(snapshots[1], observation_id=snapshots[0].observation_id)
    with pytest.raises(DuplicateRecordError):
        repository.seed_demo(location, (snapshots[0], bad))
    assert repository.get_location(location.location_id) is None
    repository.seed_demo(location, snapshots)
    assert repository.latest_snapshot(location.location_id) == snapshots[1]
    with pytest.raises(InvalidSnapshotError):
        repository.add_snapshot(
            _snapshot(
                location_id=location.location_id,
                observation_id="ce48bd54-4636-42a1-8580-ac9476c544d1",
            )
        )


def test_api_read_and_default_write_guard(tmp_path):
    repository = _repo(tmp_path)
    repository.add_location(_location())
    settings = Settings(
        database_path=repository.path, load_models=False, log_level="ERROR"
    )
    with TestClient(create_app(settings)) as client:
        assert client.get("/api/v1/locations").status_code == 200
        assert (
            client.get("/api/v1/locations/cafeteria").json()["location_id"]
            == "cafeteria"
        )
        empty = client.get("/api/v1/locations/cafeteria/queue-status").json()
        assert empty["latest"] is None
        assert empty["freshness_status"] == "unavailable"
        assert client.get("/api/v1/locations/unknown").status_code == 404
        denied = client.post("/api/v1/observations", json={"invalid": "body"})
        assert denied.status_code == 403
        assert denied.json()["code"] == "writes_disabled"


def test_authenticated_ingestion_and_readiness_transitions(tmp_path):
    repository = _repo(tmp_path)
    repository.add_location(_location())
    settings = Settings(
        database_path=repository.path,
        load_models=False,
        operator_token=TOKEN,
        freshness_seconds=300,
        log_level="ERROR",
    )
    payload = {
        "observation_id": OBS_ID,
        "location_id": "cafeteria",
        "measured_at": (datetime.now(UTC) - timedelta(seconds=5)).isoformat(),
        "queue_length": None,
        "operational_counters": 2,
        "busy_counters": None,
        "source_type": "real",
        "provenance_ref": PROVENANCE,
        "measurement_method": "manual_count",
    }
    with TestClient(create_app(settings)) as client:
        assert client.get("/api/v1/ready").json()["details"] == {
            "model_available": False,
            "database_available": True,
        }
        assert client.post("/api/v1/observations", json=payload).status_code == 401
        assert (
            client.post(
                "/api/v1/observations",
                json=payload,
                headers={
                    "Authorization": "Bearer incorrect-token-12345678901234567890"
                },
            ).status_code
            == 401
        )
        headers = {"Authorization": f"Bearer {TOKEN}"}
        created = client.post("/api/v1/observations", json=payload, headers=headers)
        assert created.status_code == 201, created.text
        assert created.json()["source_type"] == "real"
        assert created.json()["measurement_status"] == "partial"
        assert created.json()["provenance_ref"] == PROVENANCE
        status = client.get("/api/v1/locations/cafeteria/queue-status").json()
        assert status["freshness_status"] == "missing"
        assert status["latest"]["queue_length"] is None
        assert status["missing_measurements"] == ["queue_length", "busy_counters"]
        assert (
            client.post(
                "/api/v1/observations", json=payload, headers=headers
            ).status_code
            == 409
        )
        assert (
            client.post(
                "/api/v1/observations",
                json=payload | {"source_type": "synthetic"},
                headers=headers,
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/api/v1/observations",
                json=payload | {"customer_name": "not allowed"},
                headers=headers,
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/api/v1/observations",
                json=payload | {"observation_id": OBS_ID.upper()},
                headers=headers,
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/api/v1/observations",
                json=payload | {"measured_at": 0},
                headers=headers,
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/api/v1/observations",
                json=payload | {"busy_counters": 3},
                headers=headers,
            ).status_code
            == 422
        )
        repository.set_location_active("cafeteria", False)
        assert client.get("/api/v1/locations/cafeteria/queue-status").status_code == 409
        repository.path.unlink()
        assert client.get("/api/v1/locations").status_code == 503
        assert (
            client.get("/api/v1/ready").json()["details"]["database_available"] is False
        )
