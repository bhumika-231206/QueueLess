"""Supported-followup estimates; no extrapolation beyond closing."""

import numpy as np
import pandas as pd
from lifelines import KaplanMeierFitter

from queueless.analysis.inference import bootstrap_mean


def restricted(frame: pd.DataFrame, horizon: float, seed: int) -> dict:
    eligible = frame.loc[frame.potential_followup >= horizon].copy()
    allowed = eligible.wait.notna() | (eligible.status == "waiting")
    eligible = eligible.loc[allowed].copy()
    if not len(eligible):
        return {"horizon": horizon, "eligible": 0, "estimate": None}
    # This is observed min(W,tau), not an imputed completed wait.
    if ((eligible.wait.isna()) & (eligible.censor_duration < horizon)).any():
        raise ValueError("insufficient observed follow-up for restricted cohort")
    value = eligible.wait.clip(upper=horizon).fillna(horizon)
    runs = value.groupby(eligible.run_id).mean()
    return {
        "horizon": horizon,
        "eligible": len(eligible),
        "excluded": len(frame) - len(eligible),
        "customer_weighted": float(value.mean()),
        "equal_run": bootstrap_mean(runs, seed=seed),
        "known_only_same_cohort": float(eligible.wait.mean())
        if eligible.wait.notna().any()
        else None,
    }


def km(frame: pd.DataFrame, seed: int, replicates: int = 2000) -> dict:
    g = frame.loc[frame.wait.notna() | (frame.status == "waiting")].copy()
    if len(g) < 30 or g.run_id.nunique() < 10:
        return {"supported": False, "rows": len(g), "runs": g.run_id.nunique()}
    duration = g.wait.fillna(g.censor_duration).to_numpy()
    event = g.wait.notna().to_numpy()
    model = KaplanMeierFitter().fit(duration, event_observed=event)
    times = np.sort(np.unique(duration))
    grid = np.array([0, 1, 2, 5, 10, 15, 30, 60], dtype=float)
    grid = grid[grid <= duration.max()]
    risk = []
    deaths = []
    for _, r in g.groupby("run_id", sort=True):
        d = r.wait.fillna(r.censor_duration).to_numpy()
        e = r.wait.notna().to_numpy()
        risk.append((d[:, None] >= times).sum(axis=0))
        deaths.append(((d[:, None] == times) & e[:, None]).sum(axis=0))
    maxima = np.array(
        [
            r.wait.fillna(r.censor_duration).max()
            for _, r in g.groupby("run_id", sort=True)
        ]
    )
    risk = np.asarray(risk)
    deaths = np.asarray(deaths)
    rng = np.random.default_rng(seed)
    draws = []
    index = np.searchsorted(times, grid, side="right") - 1
    for start in range(0, replicates, 100):
        weights = rng.multinomial(
            len(risk),
            np.full(len(risk), 1 / len(risk)),
            size=min(100, replicates - start),
        )
        at_risk = weights @ risk
        events = weights @ deaths
        survival = np.cumprod(
            1
            - np.divide(
                events,
                at_risk,
                out=np.zeros_like(events, dtype=float),
                where=at_risk > 0,
            ),
            axis=1,
        )
        values = survival[:, np.maximum(index, 0)]
        values[:, index < 0] = 1
        # A bootstrap sample cannot provide inference after its last follow-up.
        for j, t in enumerate(grid):
            support = weights @ (maxima >= t)
            values[support == 0, j] = np.nan
        draws.append(values)
    samples = np.concatenate(draws)
    lower = []
    upper = []
    for j in range(len(grid)):
        if np.isfinite(samples[:, j]).sum() < 0.95 * replicates:
            lower.append(None)
            upper.append(None)
        else:
            a, b = np.nanquantile(samples[:, j], [0.025, 0.975])
            lower.append(float(a))
            upper.append(float(b))
    if not event.any():
        lower = [None] * len(grid)
        upper = [None] * len(grid)
    median = float(model.median_survival_time_)
    return {
        "supported": True,
        "rows": len(g),
        "runs": len(risk),
        "censored": int((~event).sum()),
        "uncertainty_note": "undefined without observed service starts"
        if not event.any()
        else "pointwise whole-run bootstrap; sparse-tail intervals may be undefined",
        "grid_minutes": grid.tolist(),
        "survival": np.atleast_1d(model.predict(grid)).tolist(),
        "ci95_lower": lower,
        "ci95_upper": upper,
        "at_risk": [int((duration >= t).sum()) for t in grid],
        "median_minutes": median if np.isfinite(median) else None,
        "maximum_followup": float(duration.max()),
        "assumption": "conditional independent censoring not established; descriptive only",
        "replicates": replicates,
    }
