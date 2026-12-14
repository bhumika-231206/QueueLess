"""Retrospective simulator-load annotations, never prediction features."""

import numpy as np
import pandas as pd


def offered_load(arrivals_per_minute: float, capacity_per_minute: float) -> float:
    if capacity_per_minute == 0:
        return np.inf if arrivals_per_minute > 0 else np.nan
    return arrivals_per_minute / capacity_per_minute


def annotate(frame: pd.DataFrame, scenarios: dict) -> pd.DataFrame:
    result = frame.copy()
    for name, g in frame.groupby("scenario_id"):
        scenario = scenarios[name]
        means = {c.service_time.mean_seconds for c in scenario.location.counters}
        if len(means) != 1:
            raise ValueError("counter identity needed for heterogeneous capacity")
        mean = next(iter(means))
        t = g.arrival_minutes.to_numpy() * 60
        rate = np.zeros(len(g))
        for seg in scenario.arrival_segments:
            rate[(t >= seg.start_seconds) & (t < seg.end_seconds)] = (
                seg.arrivals_per_minute
            )
        capacity = g.active.to_numpy() * 60 / mean
        rho = np.array(
            [offered_load(a, b) for a, b in zip(rate, capacity, strict=True)]
        )
        result.loc[g.index, "arrival_rate"] = rate
        result.loc[g.index, "capacity_rate"] = capacity
        result.loc[g.index, "rho"] = rho
        result.loc[g.index, "regime"] = np.where(
            capacity == 0,
            "zero_capacity",
            np.where(
                rho >= 1,
                "critical_or_overloaded",
                np.where(rho >= 0.9, "near_capacity", "subcritical"),
            ),
        )
        result.loc[g.index, "changing_demand"] = len(scenario.arrival_segments) > 1
        result.loc[g.index, "availability_changes"] = bool(scenario.availability_events)
    result["arrival_band"] = (result.arrival_minutes // 30).astype(int)
    return result


def comparable_burst(normal, burst) -> bool:
    from dataclasses import replace

    # Labels/location IDs are descriptive; actual counter policies must match.
    return (
        normal.location.counters == burst.location.counters
        and normal.location.discipline == burst.location.discipline
        and replace(
            burst,
            scenario_id=normal.scenario_id,
            kind=normal.kind,
            location=normal.location,
            arrival_segments=normal.arrival_segments,
        )
        == normal
    )
