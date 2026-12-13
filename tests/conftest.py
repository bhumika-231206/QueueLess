"""Deterministic engine fixture independent of the random samplers."""

from dataclasses import replace

import pytest

from queueless.domain import ArrivalRateSegment, ServiceDistribution, SimulationScenario
from queueless.simulation.scenarios import make_scenario


@pytest.fixture
def tiny_scenario() -> SimulationScenario:
    scenario = make_scenario(
        duration_seconds=40,
        configured_counters=1,
        mean_service_seconds=10,
        distribution=ServiceDistribution.DETERMINISTIC,
    )
    return replace(
        scenario,
        arrival_segments=(
            ArrivalRateSegment(start_seconds=0, end_seconds=40, arrivals_per_minute=0),
        ),
    )
