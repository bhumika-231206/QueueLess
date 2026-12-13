import numpy as np
import pytest

from queueless.domain import ArrivalRateSegment
from queueless.simulation.arrivals import poisson_arrivals


def test_zero_rate() -> None:
    assert (
        list(
            poisson_arrivals(
                (
                    ArrivalRateSegment(
                        start_seconds=0, end_seconds=20, arrivals_per_minute=0
                    ),
                ),
                np.random.default_rng(1),
            )
        )
        == []
    )


def test_rates_restart_at_boundaries() -> None:
    class FakeGenerator:
        def __init__(self) -> None:
            self.scales = []
            self.draws = iter((15, 2, 20))

        def exponential(self, scale: float) -> float:
            self.scales.append(scale)
            return next(self.draws)

    rng = FakeGenerator()
    segments = (
        ArrivalRateSegment(start_seconds=0, end_seconds=10, arrivals_per_minute=60),
        ArrivalRateSegment(start_seconds=10, end_seconds=20, arrivals_per_minute=0),
        ArrivalRateSegment(start_seconds=20, end_seconds=30, arrivals_per_minute=120),
    )
    assert list(poisson_arrivals(segments, rng)) == [22]
    assert rng.scales == [1, 0.5, 0.5]


@pytest.mark.parametrize("seed", [0, 1, 42])
def test_arrivals_order_and_replay(seed: int) -> None:
    segments = (
        ArrivalRateSegment(start_seconds=0, end_seconds=100, arrivals_per_minute=120),
    )
    first = list(poisson_arrivals(segments, np.random.default_rng(seed)))
    assert first == list(poisson_arrivals(segments, np.random.default_rng(seed)))
    assert all(0 < t < 100 for t in first)
    assert all(a < b for a, b in zip(first, first[1:], strict=False))
