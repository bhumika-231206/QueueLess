"""Causal current-arrival features. No cross-run history is presumed available."""

import numpy as np
import pandas as pd

ALLOWED = frozenset(
    {
        "minute_of_day_sin",
        "minute_of_day_cos",
        "queue",
        "active",
        "busy",
        "past_arrivals_30m",
        "past_completed_service_mean_min",
    }
)


def build(frame: pd.DataFrame) -> pd.DataFrame:
    x = frame.copy().sort_values(["run_id", "arrival_minutes"], kind="stable")
    minute = x.minute_of_day / 1440 * 2 * np.pi
    result = pd.DataFrame(index=x.index)
    result["minute_of_day_sin"] = np.sin(minute)
    result["minute_of_day_cos"] = np.cos(minute)
    result["queue"] = x.queue
    result["active"] = x.active
    result["busy"] = x.busy
    # Simulation timestamps give event occurrence, but actual feed availability is
    # not specified. Cross-run and simulator truth histories are therefore unsupported.
    result["past_arrivals_30m"] = np.nan
    result["past_completed_service_mean_min"] = np.nan
    if set(result.columns) != ALLOWED:
        raise ValueError("feature allowlist changed")
    return result
