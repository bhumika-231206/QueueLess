"""Configurable synthetic assumptions, never empirical cafeteria measurements."""

from queueless.domain import (
    ArrivalRateSegment,
    ClosingPolicy,
    CounterAvailabilityEvent,
    QueueLocationConfig,
    ScenarioKind,
    ServiceCounterConfig,
    ServiceDistribution,
    ServiceTimeConfig,
    SimulationScenario,
)


def make_scenario(
    kind: ScenarioKind = ScenarioKind.NORMAL_WEEKDAY,
    *,
    duration_seconds: float = 14400,
    mean_service_seconds: float = 180,
    configured_counters: int = 3,
    distribution: ServiceDistribution = ServiceDistribution.EXPONENTIAL,
    coefficient_of_variation: float | None = None,
    closing_policy: ClosingPolicy = ClosingPolicy.CENSOR,
    max_drain_seconds: float = 0,
    warmup_seconds: float = 0,
) -> SimulationScenario:
    """Profiles use fractions of the horizon; the default horizon is four hours."""
    from queueless.domain.validation import count, enum_value

    enum_value(kind, ScenarioKind, "kind")
    count(configured_counters, "configured_counters", 1)
    service = ServiceTimeConfig(
        distribution=distribution,
        mean_seconds=mean_service_seconds,
        coefficient_of_variation=coefficient_of_variation,
    )
    counters = tuple(
        ServiceCounterConfig(
            counter_id=f"counter-{i + 1}",
            service_time=service,
            initially_operational=not (
                kind is ScenarioKind.UNDERSTAFFING and i == configured_counters - 1
            ),
        )
        for i in range(configured_counters)
    )
    profiles = {
        ScenarioKind.QUIET_AFTERNOON: ((1, 15),),
        ScenarioKind.NORMAL_WEEKDAY: ((1, 30),),
        ScenarioKind.LUNCH_RUSH: ((0.25, 30), (0.5, 90), (1, 30)),
        ScenarioKind.UNDERSTAFFING: ((1, 45),),
        ScenarioKind.COUNTER_BREAKDOWN: ((1, 45),),
        ScenarioKind.ARRIVAL_BURST: ((0.375, 30), (100 / 240, 120), (1, 30)),
        ScenarioKind.WEEKEND: ((0.25, 15), (0.5, 30), (0.75, 45), (1, 15)),
    }
    segments = []
    start = 0.0
    for fraction, hourly_rate in profiles[kind]:
        end = fraction * duration_seconds
        segments.append(
            ArrivalRateSegment(
                start_seconds=start,
                end_seconds=end,
                arrivals_per_minute=hourly_rate / 60,
            )
        )
        start = end
    changes = ()
    if kind is ScenarioKind.COUNTER_BREAKDOWN:
        changes = (
            CounterAvailabilityEvent(
                at_seconds=duration_seconds * 0.375,
                counter_id="counter-1",
                operational=False,
            ),
            CounterAvailabilityEvent(
                at_seconds=duration_seconds * 0.5,
                counter_id="counter-1",
                operational=True,
            ),
        )
    return SimulationScenario(
        scenario_id=kind.value,
        kind=kind,
        location=QueueLocationConfig(
            location_id="synthetic-cafeteria", timezone_label="UTC", counters=counters
        ),
        duration_seconds=duration_seconds,
        arrival_segments=tuple(segments),
        availability_events=changes,
        closing_policy=closing_policy,
        max_drain_seconds=max_drain_seconds,
        warmup_seconds=warmup_seconds,
    )
