"""Service sampling in seconds; no clipping or outcome-dependent random streams."""

import math

import numpy as np

from queueless.domain import ServiceDistribution, ServiceTimeConfig
from queueless.domain.validation import require


def sample_service(config: ServiceTimeConfig, rng: np.random.Generator) -> float:
    if config.distribution is ServiceDistribution.DETERMINISTIC:
        value = float(config.mean_seconds)
    elif config.distribution is ServiceDistribution.EXPONENTIAL:
        value = float(rng.exponential(config.mean_seconds))
    else:
        sigma2 = math.log1p(config.coefficient_of_variation**2)
        value = float(
            rng.lognormal(math.log(config.mean_seconds) - sigma2 / 2, math.sqrt(sigma2))
        )
    require(
        math.isfinite(value) and value > 0, "service sample must be finite and positive"
    )
    return value
