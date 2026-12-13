import numpy as np
import pytest

from queueless.domain import ServiceDistribution, ServiceTimeConfig
from queueless.simulation.service import sample_service


@pytest.mark.parametrize("distribution", list(ServiceDistribution))
def test_service_positive_and_replay(distribution: ServiceDistribution) -> None:
    config = ServiceTimeConfig(
        distribution=distribution,
        mean_seconds=180,
        coefficient_of_variation=0.5
        if distribution is ServiceDistribution.LOGNORMAL
        else None,
    )

    def draws() -> list[float]:
        rng = np.random.default_rng(123)
        return [sample_service(config, rng) for _ in range(100)]

    values = draws()
    assert values == draws()
    assert min(values) > 0
    if distribution is ServiceDistribution.DETERMINISTIC:
        assert set(values) == {180}
