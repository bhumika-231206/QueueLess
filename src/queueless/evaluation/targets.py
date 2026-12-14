"""Outcome construction separates exact, censored, and restricted targets."""

import pandas as pd

from queueless.domain.validation import require

HORIZONS = (5.0, 15.0, 30.0)


def construct(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    valid = out.status.isin(("completed", "in_service", "waiting"))
    out["known_wait_target"] = out.wait
    for tau in HORIZONS:
        observed_or_sufficiently_censored = out.wait.notna() | (
            (out.status == "waiting") & (out.censor_duration >= tau)
        )
        followup_eligible = out.potential_followup >= tau
        eligible = followup_eligible & valid & observed_or_sufficiently_censored
        out[f"y{int(tau)}_followup_eligible"] = followup_eligible
        out[f"y{int(tau)}_eligible"] = eligible
        out[f"y{int(tau)}"] = float("nan")
        out.loc[eligible, f"y{int(tau)}"] = (
            out.loc[eligible, "wait"].fillna(tau).clip(upper=tau)
        )
        valid_tau = eligible
        out[f"service_within_{int(tau)}"] = pd.NA
        observed = out.wait.notna() & valid_tau
        censored = (out.status == "waiting") & (out.censor_duration >= tau) & valid_tau
        out.loc[observed, f"service_within_{int(tau)}"] = (
            out.loc[observed, "wait"] <= tau
        ).astype(int)
        out.loc[censored, f"service_within_{int(tau)}"] = 0
    require(
        not bool((out.loc[out.y15_eligible, "y15"].isna()).any()),
        "eligible restricted target missing",
    )
    return out
