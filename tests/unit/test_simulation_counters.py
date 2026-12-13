import pytest

from queueless.domain import ContractError, SimulationScenario
from queueless.simulation.counters import CounterState


def test_nonpreemptive_withdrawal(tiny_scenario: SimulationScenario) -> None:
    counter = CounterState(tiny_scenario.location.counters[0], True)
    counter.assign(0)
    counter.request_availability(False)
    assert counter.operational and counter.customer == 0
    with pytest.raises(ContractError):
        counter.assign(1)
    counter.complete(0)
    assert not counter.operational
    with pytest.raises(ContractError):
        counter.assign(1)
    counter.request_availability(True)
    counter.assign(1)


def test_recovery_cancels_withdrawal(tiny_scenario: SimulationScenario) -> None:
    counter = CounterState(tiny_scenario.location.counters[0], True)
    counter.assign(0)
    counter.request_availability(False)
    counter.request_availability(True)
    counter.complete(0)
    assert counter.operational and not counter.withdraw_after_service
