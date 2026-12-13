"""Validated simulation specifications; no sampling or simulation engine."""

import hashlib
import json
from dataclasses import asdict, dataclass

from queueless.domain.enums import ClosingPolicy, ScenarioKind, ServiceDistribution
from queueless.domain.validation import (
    enum_value,
    identifier,
    number,
    require,
    typed_tuple,
    unique,
)


@dataclass(frozen=True, kw_only=True)
class ServiceTimeConfig:
    distribution: ServiceDistribution
    mean_seconds: float
    coefficient_of_variation: float | None = None

    def __post_init__(self) -> None:
        enum_value(self.distribution, ServiceDistribution, "distribution")
        number(self.mean_seconds, "mean_seconds", positive=True)
        if self.distribution is ServiceDistribution.LOGNORMAL:
            number(
                self.coefficient_of_variation, "coefficient_of_variation", positive=True
            )
        else:
            require(
                self.coefficient_of_variation is None, "unused coefficient_of_variation"
            )


@dataclass(frozen=True, kw_only=True)
class ServiceCounterConfig:
    counter_id: str
    service_time: ServiceTimeConfig
    initially_operational: bool = True

    def __post_init__(self) -> None:
        identifier(self.counter_id, "counter_id")
        require(
            isinstance(self.service_time, ServiceTimeConfig), "invalid service_time"
        )
        require(
            type(self.initially_operational) is bool, "invalid initially_operational"
        )


@dataclass(frozen=True, kw_only=True)
class QueueLocationConfig:
    location_id: str
    timezone_label: str
    counters: tuple[ServiceCounterConfig, ...]
    discipline: str = "FIFO"

    def __post_init__(self) -> None:
        identifier(self.location_id, "location_id")
        identifier(self.timezone_label, "timezone_label")
        typed_tuple(self.counters, ServiceCounterConfig, "counters")
        require(bool(self.counters), "at least one configured counter is required")
        unique(tuple(c.counter_id for c in self.counters), "counter_id")
        require(self.discipline == "FIFO", "only FIFO is supported")

    @property
    def configured_counters(self) -> int:
        return len(self.counters)


@dataclass(frozen=True, kw_only=True)
class ArrivalRateSegment:
    start_seconds: float
    end_seconds: float
    arrivals_per_minute: float

    def __post_init__(self) -> None:
        number(self.start_seconds, "start_seconds")
        number(self.end_seconds, "end_seconds", positive=True)
        number(self.arrivals_per_minute, "arrivals_per_minute")
        require(
            self.end_seconds > self.start_seconds, "arrival segment must have length"
        )


@dataclass(frozen=True, kw_only=True)
class CounterAvailabilityEvent:
    at_seconds: float
    counter_id: str
    operational: bool

    def __post_init__(self) -> None:
        number(self.at_seconds, "at_seconds")
        identifier(self.counter_id, "counter_id")
        require(type(self.operational) is bool, "operational must be bool")


@dataclass(frozen=True, kw_only=True)
class SimulationScenario:
    scenario_id: str
    kind: ScenarioKind
    location: QueueLocationConfig
    duration_seconds: float
    arrival_segments: tuple[ArrivalRateSegment, ...]
    warmup_seconds: float = 0
    closing_policy: ClosingPolicy = ClosingPolicy.CENSOR
    max_drain_seconds: float = 0
    availability_events: tuple[CounterAvailabilityEvent, ...] = ()

    def __post_init__(self) -> None:
        identifier(self.scenario_id, "scenario_id")
        enum_value(self.kind, ScenarioKind, "kind")
        require(isinstance(self.location, QueueLocationConfig), "invalid location")
        number(self.duration_seconds, "duration_seconds", positive=True)
        number(self.warmup_seconds, "warmup_seconds")
        require(
            self.warmup_seconds < self.duration_seconds,
            "warmup exceeds measurement window",
        )
        enum_value(self.closing_policy, ClosingPolicy, "closing_policy")
        number(self.max_drain_seconds, "max_drain_seconds")
        require(
            (
                self.closing_policy is ClosingPolicy.CENSOR
                and self.max_drain_seconds == 0
            )
            or (
                self.closing_policy is ClosingPolicy.DRAIN
                and self.max_drain_seconds > 0
            ),
            "closing_policy and max_drain_seconds disagree",
        )
        typed_tuple(self.arrival_segments, ArrivalRateSegment, "arrival_segments")
        require(bool(self.arrival_segments), "arrival_segments cannot be empty")
        boundary = 0
        for segment in self.arrival_segments:
            require(
                segment.start_seconds == boundary,
                "arrival segments must be ordered and contiguous",
            )
            boundary = segment.end_seconds
        require(
            boundary == self.duration_seconds, "arrival segments must cover duration"
        )
        typed_tuple(
            self.availability_events, CounterAvailabilityEvent, "availability_events"
        )
        states = {c.counter_id: c.initially_operational for c in self.location.counters}
        previous_time = -1
        seen: set[tuple[float, str]] = set()
        for event in self.availability_events:
            require(
                event.counter_id in states, "unknown counter_id in availability event"
            )
            require(
                previous_time <= event.at_seconds < self.duration_seconds,
                "invalid availability event time",
            )
            key = (event.at_seconds, event.counter_id)
            require(key not in seen, "duplicate availability event")
            require(
                states[event.counter_id] != event.operational,
                "redundant availability event",
            )
            seen.add(key)
            states[event.counter_id] = event.operational
            previous_time = event.at_seconds

    def configuration_fingerprint(self) -> str:
        """SHA-256 of versioned canonical JSON, including all scenario fields."""
        payload = {
            "fingerprint_format": "queueless-config-v1",
            "scenario": asdict(self),
        }
        encoded = json.dumps(
            _canonical(payload),
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()


def _canonical(value: object) -> object:
    """Normalize integral floats; preserve sequence order and meaningful strings."""
    if isinstance(value, dict):
        return {key: _canonical(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_canonical(item) for item in value]
    if type(value) is float and value.is_integer():
        return int(value)
    return value
