"""Anonymous observations and explicitly allowlisted current-arrival features."""

from dataclasses import dataclass
from datetime import datetime

from queueless.domain.enums import (
    OBSERVATION_SCHEMA_VERSION,
    IncompleteReason,
    OutcomeStatus,
    SourceType,
)
from queueless.domain.validation import count, enum_value, identifier, require, utc


@dataclass(frozen=True, kw_only=True)
class QueueObservation:
    observation_id: str
    location_id: str
    arrival_time: datetime
    observation_end_time: datetime
    queue_length_at_arrival: int | None
    active_counters: int | None
    source_type: SourceType
    outcome_status: OutcomeStatus
    service_start_time: datetime | None = None
    service_end_time: datetime | None = None
    abandonment_time: datetime | None = None
    busy_counters_at_arrival: int | None = None
    scenario_id: str | None = None
    run_id: str | None = None
    incomplete_reason: IncompleteReason | None = None
    schema_version: str = OBSERVATION_SCHEMA_VERSION

    def __post_init__(self) -> None:
        for field in ("observation_id", "location_id"):
            identifier(getattr(self, field), field)
        require(
            self.schema_version == OBSERVATION_SCHEMA_VERSION,
            "unsupported schema_version",
        )
        enum_value(self.source_type, SourceType, "source_type")
        enum_value(self.outcome_status, OutcomeStatus, "outcome_status")
        utc(self.arrival_time, "arrival_time")
        utc(self.observation_end_time, "observation_end_time")
        require(self.arrival_time <= self.observation_end_time, "cutoff before arrival")
        for field in ("service_start_time", "service_end_time", "abandonment_time"):
            value = getattr(self, field)
            if value is not None:
                utc(value, field)
                require(
                    self.arrival_time <= value <= self.observation_end_time,
                    f"{field}: outside observation window",
                )
        start, end, abandoned = (
            self.service_start_time,
            self.service_end_time,
            self.abandonment_time,
        )
        if end is not None:
            require(
                start is not None and start <= end,
                "service_end_time before/missing start",
            )
        for field in (
            "queue_length_at_arrival",
            "active_counters",
            "busy_counters_at_arrival",
        ):
            value = getattr(self, field)
            if value is not None:
                count(value, field)
        if self.busy_counters_at_arrival is not None:
            require(
                self.active_counters is not None,
                "busy counters require operational count",
            )
            require(
                self.busy_counters_at_arrival <= self.active_counters,
                "busy counters exceed operational counters",
            )
        if self.source_type is SourceType.SYNTHETIC:
            identifier(self.scenario_id, "scenario_id")
            identifier(self.run_id, "run_id")
            require(
                self.queue_length_at_arrival is not None
                and self.active_counters is not None,
                "synthetic arrival measurements required",
            )
        else:
            require(
                self.scenario_id is None and self.run_id is None,
                "real observations cannot reference simulation runs",
            )
        if self.incomplete_reason is not None:
            enum_value(self.incomplete_reason, IncompleteReason, "incomplete_reason")
        status = self.outcome_status
        if status is OutcomeStatus.COMPLETED:
            require(
                start is not None and end is not None and abandoned is None,
                "completed observation requires service timestamps only",
            )
            require(
                self.incomplete_reason is None,
                "completed observation cannot be incomplete",
            )
        elif status is OutcomeStatus.ABANDONED:
            require(
                abandoned is not None and start is None and end is None,
                "abandonment requires exit time and no service",
            )
            require(
                self.incomplete_reason is None,
                "abandonment is a known competing outcome",
            )
        else:
            require(
                abandoned is None and end is None,
                "incomplete outcome cannot have terminal timestamp",
            )
            if status is OutcomeStatus.UNKNOWN:
                require(
                    self.incomplete_reason
                    in (IncompleteReason.LOST_OBSERVATION, IncompleteReason.UNMEASURED),
                    "unknown outcome requires missingness reason",
                )
            else:
                require(
                    self.incomplete_reason
                    in (IncompleteReason.CLOSING, IncompleteReason.OBSERVATION_CUTOFF),
                    "censored outcome requires cutoff reason",
                )
                require(
                    (start is None) == (status is OutcomeStatus.WAITING),
                    "waiting/in-service status disagrees with start",
                )

    @property
    def waiting_time_minutes(self) -> float | None:
        if self.service_start_time is None:
            return None
        return (self.service_start_time - self.arrival_time).total_seconds() / 60

    @property
    def service_duration_minutes(self) -> float | None:
        if self.service_end_time is None:
            return None
        return (self.service_end_time - self.service_start_time).total_seconds() / 60

    @property
    def waiting_lower_bound_minutes(self) -> float | None:
        if self.outcome_status is not OutcomeStatus.WAITING:
            return None
        return (self.observation_end_time - self.arrival_time).total_seconds() / 60

    @property
    def abandonment_duration_minutes(self) -> float | None:
        if self.abandonment_time is None:
            return None
        return (self.abandonment_time - self.arrival_time).total_seconds() / 60

    @property
    def idle_counters_at_arrival(self) -> int | None:
        if self.active_counters is None or self.busy_counters_at_arrival is None:
            return None
        return self.active_counters - self.busy_counters_at_arrival


@dataclass(frozen=True, kw_only=True)
class ArrivalFeatures:
    """Measurements certified by the caller as known at the arrival instant."""

    arrival_time: datetime
    queue_length_at_arrival: int | None
    active_counters: int | None
    busy_counters_at_arrival: int | None

    def __post_init__(self) -> None:
        utc(self.arrival_time, "arrival_time")
        for field in (
            "queue_length_at_arrival",
            "active_counters",
            "busy_counters_at_arrival",
        ):
            if getattr(self, field) is not None:
                count(getattr(self, field), field)
        if self.busy_counters_at_arrival is not None:
            require(
                self.active_counters is not None
                and self.busy_counters_at_arrival <= self.active_counters,
                "invalid busy counters",
            )


def extract_arrival_features(
    observation: QueueObservation, *, prediction_time: datetime
) -> ArrivalFeatures:
    """Reject earlier forecast origins; never export targets or run metadata."""
    require(isinstance(observation, QueueObservation), "expected QueueObservation")
    utc(prediction_time, "prediction_time")
    require(
        prediction_time == observation.arrival_time,
        "arrival features require prediction at arrival, not an earlier/later horizon",
    )
    return ArrivalFeatures(
        arrival_time=observation.arrival_time,
        queue_length_at_arrival=observation.queue_length_at_arrival,
        active_counters=observation.active_counters,
        busy_counters_at_arrival=observation.busy_counters_at_arrival,
    )
