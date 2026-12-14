"""Freshness decisions for measured aggregate queue states."""

from dataclasses import dataclass
from datetime import datetime

from queueless.domain.enums import SourceType
from queueless.domain.operational import OperationalLocation, QueueSnapshot
from queueless.domain.validation import count, utc
from queueless.storage.repositories import OperationalRepository


@dataclass(frozen=True, slots=True)
class QueueStatus:
    location: OperationalLocation
    latest: QueueSnapshot | None
    checked_at: datetime
    measurement_age_seconds: float | None
    freshness_status: str
    missing_measurements: tuple[str, ...]


class QueueStatusService:
    def __init__(self, repository: OperationalRepository, freshness_seconds: int):
        count(freshness_seconds, "freshness_seconds", minimum=1)
        self.repository = repository
        self.freshness_seconds = freshness_seconds

    def for_location(self, location: OperationalLocation, now: datetime) -> QueueStatus:
        utc(now, "now")
        snapshot = self.repository.latest_snapshot(location.location_id)
        if snapshot is None:
            return QueueStatus(
                location,
                None,
                now,
                None,
                "unavailable",
                ("queue_length", "operational_counters", "busy_counters"),
            )
        elapsed = (now - snapshot.measured_at).total_seconds()
        age = elapsed if elapsed >= 0 else None
        if elapsed < 0:
            status = "clock_skew"
        elif snapshot.source_type is SourceType.SYNTHETIC:
            status = "synthetic_demo"
        elif snapshot.queue_length is None:
            status = "missing"
        elif elapsed > self.freshness_seconds:
            status = "stale"
        elif snapshot.measurement_status != "complete":
            status = "partial"
        else:
            status = "fresh"
        return QueueStatus(
            location,
            snapshot,
            now,
            age,
            status,
            snapshot.missing_measurements,
        )
