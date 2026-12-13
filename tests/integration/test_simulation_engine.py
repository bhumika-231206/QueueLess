from dataclasses import replace

import pytest

from queueless.domain import (
    ClosingPolicy,
    ContractError,
    CounterAvailabilityEvent,
    OutcomeStatus,
    ScenarioKind,
    SimulationScenario,
)
from queueless.simulation import make_scenario, simulate


def test_hand_calculated_fifo(tiny_scenario: SimulationScenario) -> None:
    result = simulate(tiny_scenario, arrival_schedule=(0, 1, 2))
    assert [r.waiting_time_minutes * 60 for r in result.observations] == [0, 9, 18]
    m = result.metrics
    assert m.total_arrivals == m.completed_customers == 3
    assert m.mean_wait_minutes == pytest.approx(9 / 60)
    assert m.average_queue_length == pytest.approx(27 / 40)
    assert m.maximum_queue_length == 2
    assert m.operational_utilization == pytest.approx(30 / 40)
    assert m.throughput_per_hour == 270


def test_event_invariants_and_capacity() -> None:
    result = simulate(make_scenario(ScenarioKind.LUNCH_RUSH))
    starts, ends = {}, {}
    previous = 0
    for event in result.events:
        assert event.time_seconds >= previous
        previous = event.time_seconds
        assert event.queue_length >= 0
        assert 0 <= event.busy_counters <= event.operational_counters <= 3
        if event.kind == "service_start":
            assert event.customer not in starts
            starts[event.customer] = event.time_seconds
        if event.kind == "service_end":
            assert event.customer not in ends
            assert starts[event.customer] <= event.time_seconds
            ends[event.customer] = event.time_seconds
    assert (
        result.metrics.total_arrivals
        == result.metrics.completed_customers + result.metrics.unfinished_customers
    )
    assert all(
        r.service_start_time is None or r.service_start_time >= r.arrival_time
        for r in result.observations
    )


def test_outage_completion_arrival_tie(tiny_scenario: SimulationScenario) -> None:
    scenario = replace(
        tiny_scenario,
        availability_events=(
            CounterAvailabilityEvent(
                at_seconds=10, counter_id="counter-1", operational=False
            ),
            CounterAvailabilityEvent(
                at_seconds=20, counter_id="counter-1", operational=True
            ),
        ),
    )
    result = simulate(scenario, arrival_schedule=(0, 1, 10))
    starts = [e.time_seconds for e in result.events if e.kind == "service_start"]
    assert starts == [0, 20, 30]
    assert [
        e.kind for e in result.events if e.time_seconds == 10 and e.kind != "state"
    ] == ["service_end", "availability", "arrival"]


def test_busy_outage_finishes_service(tiny_scenario: SimulationScenario) -> None:
    scenario = replace(
        tiny_scenario,
        availability_events=(
            CounterAvailabilityEvent(
                at_seconds=5, counter_id="counter-1", operational=False
            ),
        ),
    )
    result = simulate(scenario, arrival_schedule=(0, 1))
    assert result.observations[0].outcome_status is OutcomeStatus.COMPLETED
    assert result.observations[1].outcome_status is OutcomeStatus.WAITING
    assert result.metrics.operational_utilization == 1
    assert result.metrics.configured_utilization == 0.25


def test_closing_and_drain_boundary(tiny_scenario: SimulationScenario) -> None:
    short = replace(
        tiny_scenario,
        duration_seconds=10,
        arrival_segments=(replace(tiny_scenario.arrival_segments[0], end_seconds=10),),
    )
    censored = simulate(short, arrival_schedule=(0, 8, 9, 10))
    assert censored.metrics.total_arrivals == 3
    assert [r.outcome_status for r in censored.observations] == [
        OutcomeStatus.COMPLETED,
        OutcomeStatus.IN_SERVICE,
        OutcomeStatus.WAITING,
    ]
    drain = simulate(
        replace(short, closing_policy=ClosingPolicy.DRAIN, max_drain_seconds=20),
        arrival_schedule=(0, 8, 9),
    )
    assert drain.metrics.completed_customers == 3
    assert drain.metrics.average_queue_length == pytest.approx(0.3)
    assert drain.metrics.little_boundary_correction == pytest.approx(-1)
    assert drain.metrics.little_corrected_residual == pytest.approx(0, abs=1e-12)
    assert drain.metrics.throughput_per_hour == 0  # Completion at closing excluded.


def test_bounded_drain_when_no_counter_available(
    tiny_scenario: SimulationScenario,
) -> None:
    location = replace(
        tiny_scenario.location,
        counters=(
            replace(tiny_scenario.location.counters[0], initially_operational=False),
        ),
    )
    scenario = replace(
        tiny_scenario,
        location=location,
        closing_policy=ClosingPolicy.DRAIN,
        max_drain_seconds=10,
    )
    result = simulate(scenario, arrival_schedule=(0, 1))
    assert result.metrics.unfinished_customers == 2
    assert result.metrics.mean_wait_minutes is None
    assert result.metrics.operational_utilization is None
    assert result.metrics.configured_utilization == 0
    assert (
        result.run.simulated_end_time - result.run.simulated_start_time
    ).total_seconds() == 50


def test_warmup_preserves_customers(tiny_scenario: SimulationScenario) -> None:
    result = simulate(
        replace(tiny_scenario, warmup_seconds=5), arrival_schedule=(0, 1, 2, 6)
    )
    assert len(result.observations) == 4
    assert result.metrics.cohort_arrivals == 1
    assert result.metrics.known_wait_count == 1
    assert result.metrics.mean_wait_minutes == 24 / 60


def test_zero_arrivals_and_empty_drain(tiny_scenario: SimulationScenario) -> None:
    result = simulate(
        replace(tiny_scenario, closing_policy=ClosingPolicy.DRAIN, max_drain_seconds=10)
    )
    assert result.metrics.total_arrivals == 0
    assert (
        result.metrics.average_queue_length == result.metrics.maximum_queue_length == 0
    )
    assert result.metrics.mean_wait_minutes is None
    assert (
        result.run.simulated_end_time - result.run.simulated_start_time
    ).total_seconds() == 40


def test_replay_and_summary_equivalence() -> None:
    scenario = make_scenario()
    first = simulate(scenario)
    second = simulate(scenario)
    summary = simulate(scenario, summary_only=True)
    assert first.events == second.events
    assert first.observations == second.observations
    assert first.metrics == second.metrics == summary.metrics
    assert summary.events == summary.observations == ()
    assert first.run.run_id == second.run.run_id == summary.run.run_id


@pytest.mark.parametrize("kind", list(ScenarioKind))
def test_all_scenario_factories(kind: ScenarioKind) -> None:
    result = simulate(make_scenario(kind), summary_only=True)
    assert result.metrics.total_arrivals >= 0
    assert result.run.scenario_id == kind.value


@pytest.mark.parametrize("schedule", [(-1,), (2, 1), (float("nan"),)])
def test_bad_test_schedule_rejected(
    tiny_scenario: SimulationScenario, schedule: tuple
) -> None:
    with pytest.raises(ContractError):
        simulate(tiny_scenario, arrival_schedule=schedule)


def test_nonpositive_service_rejected(tiny_scenario: SimulationScenario) -> None:
    with pytest.raises(ContractError):
        simulate(
            tiny_scenario,
            arrival_schedule=(0,),
            service_sampler=lambda counter, customer: 0,
        )
