"""Shared external-prediction evaluation and paired whole-run uncertainty."""

import numpy as np
import pandas as pd

from queueless.evaluation.metrics import binary, regression

ERRORS = ("mae", "rmse", "median_absolute_error", "bias", "p90_absolute_error")


def score(actual, predicted) -> dict:
    y, p = np.asarray(actual, float), np.asarray(predicted, float)
    result = regression(y, p)
    result.update(
        n=int((np.isfinite(y) & np.isfinite(p)).sum()),
        target_coverage=float(np.isfinite(y).mean()) if len(y) else None,
        prediction_coverage=float(np.isfinite(p[np.isfinite(y)]).mean())
        if np.isfinite(y).any()
        else None,
        overall_prediction_coverage=float(np.isfinite(p).mean()) if len(p) else None,
    )
    return result


def report(
    frame: pd.DataFrame, target: str, predictions, rates: dict | None = None
) -> dict:
    y, p = np.asarray(frame[target], float), np.asarray(predictions, float)
    runs = []
    for _, indices in frame.groupby("run_id", sort=True).indices.items():
        result = score(y[indices], p[indices])
        if result["n"]:
            runs.append(result)
    equal = {k: float(np.mean([r[k] for r in runs])) if runs else None for k in ERRORS}
    masks = {
        "queue_empty": frame.queue == 0,
        "queue_short_1_to_2": frame.queue.between(1, 2),
        "queue_long_3_plus": frame.queue >= 3,
        "zero_capacity": frame.active == 0,
        "missing_state": frame[["queue", "active", "busy"]].isna().any(axis=1),
    }
    if rates is not None:
        rho = rates["lambda"] / (rates["mu"] * frame.active.where(frame.active > 0))
        masks.update(
            load_low=rho < 0.5,
            load_moderate=(rho >= 0.5) & (rho < 0.9),
            load_near_capacity=(rho >= 0.9) & (rho < 1),
            load_unstable=rho >= 1,
        )
    return {
        "customer_weighted": score(y, p),
        "equal_run_mean_metrics": equal,
        "supported_runs": len(runs),
        "total_runs": int(frame.run_id.nunique()),
        "regimes": {
            name: score(y[np.asarray(mask)], p[np.asarray(mask)])
            for name, mask in masks.items()
        },
    }


def paired(frame, actual, first, second, seed=2026121502, replicates=2000) -> dict:
    y, a, b = (np.asarray(x, float) for x in (actual, first, second))
    mask = np.isfinite(y) & np.isfinite(a) & np.isfinite(b)
    table = frame.loc[mask, ["run_id", "scenario_id"]].copy()
    table["error_sum"] = np.abs(a[mask] - y[mask]) - np.abs(b[mask] - y[mask])
    table["n"] = 1
    runs = table.groupby(["scenario_id", "run_id"], sort=True)[["error_sum", "n"]].sum()
    if runs.empty:
        return {"customers": 0, "runs": 0, "customer_weighted": None, "equal_run": None}
    if (table.groupby("run_id").scenario_id.nunique() > 1).any():
        raise ValueError("run stratum inconsistency")
    rng = np.random.default_rng(seed)
    sums = np.zeros(replicates)
    counts = np.zeros(replicates)
    equal = np.zeros(replicates)
    for _, g in runs.groupby(level=0, sort=True):
        values = g.error_sum.to_numpy()
        n = g.n.to_numpy()
        sampled = rng.integers(0, len(g), (replicates, len(g)))
        sums += values[sampled].sum(axis=1)
        counts += n[sampled].sum(axis=1)
        equal += (values / n)[sampled].sum(axis=1)

    def interval(point, draws):
        return {
            "mae_difference": float(point),
            "ci95": [float(v) for v in np.quantile(draws, [0.025, 0.975])],
        }

    return {
        "customers": int(mask.sum()),
        "runs": len(runs),
        "replicates": replicates,
        "seed": seed,
        "composition": {
            str(k): int(v)
            for k, v in table.scenario_id.value_counts().sort_index().items()
        },
        "runs_per_stratum": {str(k): int(len(g)) for k, g in runs.groupby(level=0)},
        "customer_weighted": interval(
            runs.error_sum.sum() / runs.n.sum(), sums / counts
        ),
        "equal_run": interval((runs.error_sum / runs.n).mean(), equal / len(runs)),
        "interpretation": "first minus second; descriptive pointwise intervals",
    }


def probability_report(actual, predicted) -> dict:
    y, p = np.asarray(actual, float), np.asarray(predicted, float)
    result = binary(y, p)
    result["calibration_bins"] = []
    for lo in np.arange(0, 1, 0.1):
        mask = (
            np.isfinite(y)
            & np.isfinite(p)
            & (p >= lo)
            & ((p < lo + 0.1) if lo < 0.89 else (p <= 1))
        )
        result["calibration_bins"].append(
            {
                "lower": round(float(lo), 1),
                "upper": round(float(lo + 0.1), 1),
                "n": int(mask.sum()),
                "mean_probability": float(p[mask].mean()) if mask.any() else None,
                "event_rate": float(y[mask].mean()) if mask.any() else None,
                "sparse": int(mask.sum()) < 30,
            }
        )
    return result
