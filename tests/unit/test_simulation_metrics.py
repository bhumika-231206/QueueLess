import pytest

from queueless.domain import ContractError
from queueless.simulation.metrics import StateIntegrator


def test_time_weighting_and_warmup_clip() -> None:
    metric = StateIntegrator(5, 15)
    metric.advance(10, 2, 1, 2)
    metric.advance(20, 1, 2, 2)
    assert metric.queue_area == 15
    assert metric.busy_area == 15
    assert metric.operational_area == 20
    assert metric.maximum_queue == 2


@pytest.mark.parametrize(
    "now,q,busy,active", [(0, -1, 0, 1), (0, 0, 2, 1), (-1, 0, 0, 1)]
)
def test_invalid_event_state(now: float, q: int, busy: int, active: int) -> None:
    with pytest.raises(ContractError):
        StateIntegrator(0, 10).advance(now, q, busy, active)
