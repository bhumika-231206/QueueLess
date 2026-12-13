import os
import subprocess
import sys
from dataclasses import replace

import pytest

from queueless.domain import (
    ArrivalRateSegment,
    ClosingPolicy,
    ContractError,
    CounterAvailabilityEvent,
    QueueLocationConfig,
    ScenarioKind,
    ServiceDistribution,
    ServiceTimeConfig,
    SimulationScenario,
)


@pytest.mark.parametrize("kind", list(ScenarioKind))
def test_all_scenario_labels(scenario: SimulationScenario, kind: ScenarioKind) -> None:
    assert replace(scenario, kind=kind).kind is kind


def test_zero_arrival_rate_and_warmup(scenario: SimulationScenario) -> None:
    segment = replace(scenario.arrival_segments[0], arrivals_per_minute=0)
    assert replace(scenario, arrival_segments=(segment,), warmup_seconds=0)


def test_drain_and_breakdown(scenario: SimulationScenario) -> None:
    events = (
        CounterAvailabilityEvent(
            at_seconds=10, counter_id="counter-1", operational=False
        ),
        CounterAvailabilityEvent(
            at_seconds=20, counter_id="counter-1", operational=True
        ),
    )
    assert replace(
        scenario,
        availability_events=events,
        closing_policy=ClosingPolicy.DRAIN,
        max_drain_seconds=60,
    )


@pytest.mark.parametrize(
    "distribution,cv",
    [
        (ServiceDistribution.EXPONENTIAL, None),
        (ServiceDistribution.DETERMINISTIC, None),
        (ServiceDistribution.LOGNORMAL, 0.5),
    ],
)
def test_service_distributions(
    distribution: ServiceDistribution, cv: float | None
) -> None:
    assert ServiceTimeConfig(
        distribution=distribution, mean_seconds=1, coefficient_of_variation=cv
    )


@pytest.mark.parametrize(
    "value", [0, -1, True, float("nan"), float("inf"), "60", 10**1000]
)
def test_invalid_service_mean(value: object) -> None:
    with pytest.raises(ContractError):
        ServiceTimeConfig(
            distribution=ServiceDistribution.EXPONENTIAL, mean_seconds=value
        )


@pytest.mark.parametrize(
    "distribution,cv",
    [
        (ServiceDistribution.LOGNORMAL, None),
        (ServiceDistribution.LOGNORMAL, 0),
        (ServiceDistribution.LOGNORMAL, -1),
        (ServiceDistribution.EXPONENTIAL, 1),
    ],
)
def test_invalid_service_shape(
    distribution: ServiceDistribution, cv: float | None
) -> None:
    with pytest.raises(ContractError):
        ServiceTimeConfig(
            distribution=distribution, mean_seconds=60, coefficient_of_variation=cv
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("duration_seconds", 0),
        ("warmup_seconds", 3600),
        ("warmup_seconds", -1),
        ("arrival_segments", ()),
        ("arrival_segments", []),
        ("max_drain_seconds", 1),
        ("closing_policy", ClosingPolicy.DRAIN),
        ("kind", "weekday"),
    ],
)
def test_invalid_scenario(
    scenario: SimulationScenario, field: str, value: object
) -> None:
    with pytest.raises(ContractError):
        replace(scenario, **{field: value})


@pytest.mark.parametrize("start,end", [(1, 3600), (0, 3599), (0, 3601)])
def test_incomplete_arrival_coverage(
    scenario: SimulationScenario, start: int, end: int
) -> None:
    with pytest.raises(ContractError):
        replace(
            scenario,
            arrival_segments=(
                ArrivalRateSegment(
                    start_seconds=start, end_seconds=end, arrivals_per_minute=1
                ),
            ),
        )


def test_overlapping_segments(scenario: SimulationScenario) -> None:
    with pytest.raises(ContractError):
        replace(
            scenario,
            arrival_segments=(
                ArrivalRateSegment(
                    start_seconds=0, end_seconds=100, arrivals_per_minute=1
                ),
                ArrivalRateSegment(
                    start_seconds=99, end_seconds=3600, arrivals_per_minute=1
                ),
            ),
        )


@pytest.mark.parametrize(
    "counter,at,operational",
    [("missing", 1, False), ("counter-1", 3600, False), ("counter-1", 1, True)],
)
def test_invalid_availability(
    scenario: SimulationScenario, counter: str, at: int, operational: bool
) -> None:
    with pytest.raises(ContractError):
        replace(
            scenario,
            availability_events=(
                CounterAvailabilityEvent(
                    at_seconds=at, counter_id=counter, operational=operational
                ),
            ),
        )


def test_duplicate_counter_and_empty_location(location: QueueLocationConfig) -> None:
    for counters in ((), location.counters * 2):
        with pytest.raises(ContractError):
            replace(location, counters=counters)


def test_multiple_counters_and_piecewise_arrivals(scenario: SimulationScenario) -> None:
    first = scenario.location.counters[0]
    second = replace(first, counter_id="counter-2", initially_operational=False)
    location = replace(scenario.location, counters=(first, second))
    segments = (
        ArrivalRateSegment(start_seconds=0, end_seconds=1800, arrivals_per_minute=0),
        ArrivalRateSegment(start_seconds=1800, end_seconds=3600, arrivals_per_minute=2),
    )
    configured = replace(scenario, location=location, arrival_segments=segments)
    assert configured.location.configured_counters == 2
    assert (
        configured.configuration_fingerprint() != scenario.configuration_fingerprint()
    )


def test_duplicate_simultaneous_counter_events(scenario: SimulationScenario) -> None:
    events = (
        CounterAvailabilityEvent(
            at_seconds=10, counter_id="counter-1", operational=False
        ),
        CounterAvailabilityEvent(
            at_seconds=10, counter_id="counter-1", operational=True
        ),
    )
    with pytest.raises(ContractError, match="duplicate availability"):
        replace(scenario, availability_events=events)


def test_fingerprint_stability_and_numeric_equivalence(
    scenario: SimulationScenario,
) -> None:
    assert len(scenario.configuration_fingerprint()) == 64
    equivalent = replace(scenario, duration_seconds=3600.0, warmup_seconds=0.0)
    assert (
        equivalent.configuration_fingerprint() == scenario.configuration_fingerprint()
    )


def test_fingerprint_changes_with_configuration(scenario: SimulationScenario) -> None:
    changed_rate = replace(scenario.arrival_segments[0], arrivals_per_minute=0.75)
    changed_service = replace(
        scenario.location.counters[0].service_time, mean_seconds=90
    )
    changed_counter = replace(
        scenario.location.counters[0], service_time=changed_service
    )
    variants = (
        replace(scenario, arrival_segments=(changed_rate,)),
        replace(
            scenario, location=replace(scenario.location, counters=(changed_counter,))
        ),
        replace(scenario, warmup_seconds=10),
        replace(scenario, closing_policy=ClosingPolicy.DRAIN, max_drain_seconds=60),
    )
    assert all(
        v.configuration_fingerprint() != scenario.configuration_fingerprint()
        for v in variants
    )


def test_fingerprint_independent_of_python_hash_seed() -> None:
    code = """
from queueless.domain import *
counter = ServiceCounterConfig(counter_id='c', service_time=ServiceTimeConfig(distribution=ServiceDistribution.DETERMINISTIC, mean_seconds=1))
location = QueueLocationConfig(location_id='l', timezone_label='UTC', counters=(counter,))
scenario = SimulationScenario(scenario_id='s', kind=ScenarioKind.NORMAL_WEEKDAY, location=location, duration_seconds=10, arrival_segments=(ArrivalRateSegment(start_seconds=0,end_seconds=10,arrivals_per_minute=1),))
print(scenario.configuration_fingerprint())
"""
    results = [
        subprocess.check_output(
            [sys.executable, "-B", "-c", code],
            env={**os.environ, "PYTHONHASHSEED": seed},
            text=True,
        ).strip()
        for seed in ("1", "42")
    ]
    assert results[0] == results[1]
