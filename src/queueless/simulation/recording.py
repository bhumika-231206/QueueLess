"""Internal event state and conversion to the existing observation schema."""

import math
from dataclasses import dataclass
from datetime import datetime, timedelta

from queueless.domain import (
    IncompleteReason,
    OutcomeStatus,
    QueueObservation,
    SimulationScenario,
    SourceType,
)
from queueless.domain.validation import require


@dataclass
class CustomerRecord:
    arrival: float
    queue_at_arrival: int
    active_at_arrival: int
    busy_at_arrival: int
    start: float | None = None
    end: float | None = None

    def begin(self, now: float) -> None:
        require(
            self.start is None and now >= self.arrival,
            "duplicate service or service before arrival",
        )
        self.start = now

    def finish(self, now: float) -> None:
        require(
            self.start is not None and self.end is None and now >= self.start,
            "invalid service completion",
        )
        self.end = now


@dataclass(frozen=True)
class SimulationEvent:
    time_seconds: float
    kind: str
    customer: int | None
    counter_id: str | None
    queue_length: int
    busy_counters: int
    operational_counters: int


def timestamp(origin: datetime, seconds: float) -> datetime:
    """Floor to microseconds; raw event times remain available without rounding."""
    return origin + timedelta(microseconds=math.floor(seconds * 1_000_000))


def observation(
    record: CustomerRecord,
    index: int,
    *,
    scenario: SimulationScenario,
    origin: datetime,
    run_id: str,
    end: float,
) -> QueueObservation:
    completed = record.end is not None
    status = (
        OutcomeStatus.COMPLETED
        if completed
        else OutcomeStatus.WAITING
        if record.start is None
        else OutcomeStatus.IN_SERVICE
    )
    reason = (
        None
        if completed
        else IncompleteReason.CLOSING
        if end == scenario.duration_seconds
        else IncompleteReason.OBSERVATION_CUTOFF
    )
    return QueueObservation(
        observation_id=f"{run_id}:{index}",
        location_id=scenario.location.location_id,
        arrival_time=timestamp(origin, record.arrival),
        service_start_time=None
        if record.start is None
        else timestamp(origin, record.start),
        service_end_time=None if record.end is None else timestamp(origin, record.end),
        observation_end_time=timestamp(origin, record.end if completed else end),
        queue_length_at_arrival=record.queue_at_arrival,
        active_counters=record.active_at_arrival,
        busy_counters_at_arrival=record.busy_at_arrival,
        source_type=SourceType.SYNTHETIC,
        scenario_id=scenario.scenario_id,
        run_id=run_id,
        outcome_status=status,
        incomplete_reason=reason,
    )
