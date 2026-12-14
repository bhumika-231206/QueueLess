"""Explicit SQLite initialization and opt-in fictional synthetic demo seed."""

import argparse
from datetime import UTC, datetime
from pathlib import Path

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


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="QueueLess SQLite operations")
    parser.add_argument("--database", type=Path, default=DEFAULT_DB)
    parser.add_argument("command", choices=("init", "seed-demo"))
    args = parser.parse_args(argv)
    repository = SQLiteOperationalRepository(args.database)
    if args.command == "init":
        repository.initialize()
        print(f"Initialized schema v1: {repository.path}")
    else:
        if not repository.is_ready():
            parser.error("initialize the database before seeding")
        location, snapshots = demo_records()
        repository.seed_demo(location, snapshots)
        print(
            f"Seeded {location.location_id}: {len(snapshots)} "
            "fixed synthetic demo snapshots"
        )


if __name__ == "__main__":
    main()
