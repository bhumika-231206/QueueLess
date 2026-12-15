"""Necessary cross-model feasibility checks for restricted 15-minute waits.

These bounds are not an accuracy or calibration test. They apply only if the
point and service-start probabilities describe the same wait distribution.
"""

import math
from dataclasses import dataclass
from typing import Literal

TOLERANCE_MINUTES = 1e-9


@dataclass(frozen=True, slots=True)
class Feasibility:
    status: Literal["compatible", "incompatible", "unavailable"]
    reason: str | None
    lower_minutes: float | None = None
    upper_minutes: float | None = None


def probability_issue(values: tuple[float, float, float] | None) -> str | None:
    if values is None:
        return "probability_output_unavailable"
    if not all(math.isfinite(value) and 0 <= value <= 1 for value in values):
        return "invalid_probability_output"
    if values[0] > values[1] or values[1] > values[2]:
        return "nonmonotonic_probability_output"
    return None


def assess(
    point_minutes: float, values: tuple[float, float, float] | None
) -> Feasibility:
    """Check inclusive necessary bounds, allowing 1e-9 min numeric slack."""
    issue = probability_issue(values)
    if issue is not None:
        return Feasibility("unavailable", issue)
    assert values is not None  # Narrowed by probability_issue.
    if not math.isfinite(point_minutes) or not 0 <= point_minutes <= 15:
        return Feasibility("unavailable", "invalid_point_output")
    p5, p15, _ = values
    lower = 5 * (1 - p5) + 10 * (1 - p15)
    upper = 5 + 10 * (1 - p5)
    if (
        point_minutes < lower - TOLERANCE_MINUTES
        or point_minutes > upper + TOLERANCE_MINUTES
    ):
        return Feasibility(
            "incompatible", "point_probability_disagreement", lower, upper
        )
    return Feasibility("compatible", None, lower, upper)
