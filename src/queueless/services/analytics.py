"""Observation-weighted analytics over bounded aggregate snapshots."""

from collections import Counter
from datetime import UTC, datetime, timedelta
from statistics import mean, median

from queueless.domain.operational import QueueSnapshot


def _stats(values: list[int]) -> dict[str, float | int | None]:
    return {
        "mean": mean(values) if values else None,
        "median": median(values) if values else None,
        "maximum": max(values) if values else None,
    }


def summarize_snapshots(
    snapshots: list[QueueSnapshot], start: datetime, end: datetime, bucket_minutes: int
) -> dict[str, object]:
    """Use measured time and [start, end); missing measurements remain missing."""
    width = timedelta(minutes=bucket_minutes)
    bucket_count = (end - start + width - timedelta(microseconds=1)) // width
    buckets: list[dict[str, object]] = []
    for index in range(bucket_count):
        lower = start + index * width
        upper = min(lower + width, end)
        rows = [row for row in snapshots if lower <= row.measured_at < upper]
        queue = [row.queue_length for row in rows if row.queue_length is not None]
        buckets.append(
            {
                "start": lower,
                "end": upper,
                "measurement_count": len(rows),
                "queue_measurement_count": len(queue),
                "queue_length": _stats(queue),
            }
        )
    queue = [row.queue_length for row in snapshots if row.queue_length is not None]
    operational = [
        row.operational_counters
        for row in snapshots
        if row.operational_counters is not None
    ]
    busy = [row.busy_counters for row in snapshots if row.busy_counters is not None]
    utilization = [
        row.busy_counters / row.operational_counters
        for row in snapshots
        if row.operational_counters is not None
        and row.operational_counters > 0
        and row.busy_counters is not None
    ]
    peaks = sorted(
        (bucket for bucket in buckets if bucket["queue_length"]["maximum"] is not None),
        key=lambda bucket: (-bucket["queue_length"]["maximum"], bucket["start"]),
    )[:3]
    return {
        "window_start": start,
        "window_end": end,
        "bucket_minutes": bucket_minutes,
        "measurement_count": len(snapshots),
        "occupied_bucket_count": sum(
            bool(bucket["measurement_count"]) for bucket in buckets
        ),
        "bucket_count": len(buckets),
        "queue_length": _stats(queue),
        "operational_counters": _stats(operational),
        "busy_counters": _stats(busy),
        "mean_counter_utilization": mean(utilization) if utilization else None,
        "utilization_measurement_count": len(utilization),
        "missing_measurement_counts": {
            name: sum(getattr(row, name) is None for row in snapshots)
            for name in ("queue_length", "operational_counters", "busy_counters")
        },
        "measurement_status_counts": dict(
            Counter(row.measurement_status for row in snapshots)
        ),
        "method_counts": dict(Counter(row.measurement_method for row in snapshots)),
        "provenance_counts": dict(Counter(row.provenance_ref for row in snapshots)),
        "buckets": buckets,
        "peak_periods": peaks,
        "time_weighted_queue_length": None,
        "actual_wait_minutes": None,
        "throughput": None,
        "arrival_rate": None,
        "statistics_weighting": "per_observation",
        "generated_at": datetime.now(UTC),
    }
