"""Explicit SQLite initialization and opt-in fictional synthetic demo seed."""

import argparse
import hashlib
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

from queueless.api.settings import DEFAULT_DB
from queueless.domain.enums import SourceType
from queueless.domain.operational import OperationalLocation, QueueSnapshot
from queueless.storage.sqlite import SQLiteOperationalRepository


def _utc(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)


def demo_records() -> tuple[OperationalLocation, tuple[QueueSnapshot, ...]]:
    """Fixed fictional examples, independent of research datasets and current time."""
    location = OperationalLocation(
        location_id="demo_canteen",
        display_name="Fictional Campus Canteen (Synthetic Demo)",
        timezone_label="UTC",
        configured_counters=3,
        is_active=True,
        location_kind="synthetic_demo",
        created_at=_utc("2026-01-15T11:00:00Z"),
    )
    provenance = "f6b2a198-52f4-4e63-8572-6a45c3f22ac1"
    snapshots = (
        QueueSnapshot(
            observation_id="b222c913-1b46-4b61-8bf6-95ee58c85fa1",
            location_id=location.location_id,
            measured_at=_utc("2026-01-15T12:00:00Z"),
            ingested_at=_utc("2026-01-15T12:01:00Z"),
            queue_length=2,
            operational_counters=3,
            busy_counters=2,
            source_type=SourceType.SYNTHETIC,
            provenance_ref=provenance,
            measurement_method="synthetic_demo",
        ),
        QueueSnapshot(
            observation_id="b222c913-1b46-4b61-8bf6-95ee58c85fa2",
            location_id=location.location_id,
            measured_at=_utc("2026-01-15T12:03:00Z"),
            ingested_at=_utc("2026-01-15T12:04:00Z"),
            queue_length=4,
            operational_counters=3,
            busy_counters=3,
            source_type=SourceType.SYNTHETIC,
            provenance_ref=provenance,
            measurement_method="synthetic_demo",
        ),
    )
    return location, snapshots


def _demo_uuid(label: str) -> str:
    """Stable anonymous UUID4-shaped identifier for fixed fictional records."""
    return str(UUID(bytes=hashlib.sha256(label.encode()).digest()[:16], version=4))


def demo_history_records() -> tuple[OperationalLocation, tuple[QueueSnapshot, ...]]:
    """Optional fictional aggregate history, separate from the fixed demo."""
    location = OperationalLocation(
        location_id="demo_history_canteen",
        display_name="Fictional History Canteen (Synthetic Demo)",
        timezone_label="UTC",
        configured_counters=3,
        is_active=True,
        location_kind="synthetic_demo",
        created_at=_utc("2026-01-15T08:00:00Z"),
    )
    # Each tuple is a recorded aggregate state: UTC time, queue, operational,
    # busy. None is a missing measurement, never a measured zero.
    states = (
        ("08:30", 1, 2, 1),
        ("08:45", 2, 2, 2),
        ("09:00", 3, 3, 2),
        ("09:15", 2, 3, 2),
        ("09:30", None, 3, 2),
        ("09:45", 1, 2, 1),
        ("10:00", 0, 2, 0),
        ("10:15", None, None, None),
        ("10:30", 2, 2, None),
        ("10:45", 4, 2, 2),
        ("11:00", 5, 3, 3),
        ("11:15", 7, 3, 3),
        ("11:30", 9, 3, 3),
        ("11:45", 8, 3, 3),
        ("12:00", 6, 3, 3),
        ("12:15", 5, 2, 2),
        ("12:30", 3, 2, 2),
        ("12:45", 2, 3, 1),
        ("13:00", 1, 3, 1),
        ("13:15", 0, 3, 0),
    )
    provenance = _demo_uuid("queueless:phase6c:fictional-history:provenance")
    snapshots = tuple(
        QueueSnapshot(
            observation_id=_demo_uuid(f"queueless:phase6c:history:{index}"),
            location_id=location.location_id,
            measured_at=_utc(f"2026-01-15T{time}:00Z"),
            ingested_at=_utc(f"2026-01-15T{time}:30Z"),
            queue_length=queue,
            operational_counters=operational,
            busy_counters=busy,
            source_type=SourceType.SYNTHETIC,
            provenance_ref=provenance,
            measurement_method="synthetic_demo",
        )
        for index, (time, queue, operational, busy) in enumerate(states)
    )
    return location, snapshots


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="QueueLess SQLite operations")
    parser.add_argument("--database", type=Path, default=DEFAULT_DB)
    parser.add_argument("command", choices=("init", "seed-demo", "seed-demo-history"))
    args = parser.parse_args(argv)
    repository = SQLiteOperationalRepository(args.database)
    if args.command == "init":
        repository.initialize()
        print(f"Initialized schema v1: {repository.path}")
    else:
        if not repository.is_ready():
            parser.error("initialize the database before seeding")
        location, snapshots = (
            demo_records() if args.command == "seed-demo" else demo_history_records()
        )
        repository.seed_demo(location, snapshots)
        print(
            f"Seeded {location.location_id}: {len(snapshots)} "
            "fixed synthetic demo snapshots"
        )


if __name__ == "__main__":
    main()
