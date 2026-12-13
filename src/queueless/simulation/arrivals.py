"""Piecewise Poisson arrivals: restart exponential sampling at rate boundaries."""

from collections.abc import Iterator

import numpy as np

from queueless.domain import ArrivalRateSegment
from queueless.domain.validation import require


def poisson_arrivals(
    segments: tuple[ArrivalRateSegment, ...], rng: np.random.Generator
) -> Iterator[float]:
    for segment in segments:
        if segment.arrivals_per_minute == 0:
            continue
        now = float(segment.start_seconds)
        while True:
            delay = float(rng.exponential(60 / segment.arrivals_per_minute))
            require(
                np.isfinite(delay) and delay > 0 and now + delay > now,
                "arrival sample failed to advance time",
            )
            now += delay
            if now >= segment.end_seconds:
                break
            yield now
