"""Whole-run stratified resampling; no customer independence assumption."""

import numpy as np
import pandas as pd


def bootstrap_mean(
    values, *, seed: int, replicates: int = 2000, minimum_runs: int = 10
) -> dict:
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    result = {
        "runs": len(x),
        "estimate": float(x.mean()) if len(x) else None,
        "ci95": None,
        "replicates": replicates,
    }
    if len(x) < minimum_runs:
        return result
    rng = np.random.default_rng(seed)
    draws = np.empty(replicates)
    for start in range(0, replicates, 100):
        stop = min(start + 100, replicates)
        draws[start:stop] = x[rng.integers(0, len(x), (stop - start, len(x)))].mean(
            axis=1
        )
    result["ci95"] = np.quantile(draws, [0.025, 0.975], method="linear").tolist()
    return result


def stratified_run_mean(
    runs: pd.DataFrame, column: str, seed: int, replicates: int = 2000
) -> dict:
    rng = np.random.default_rng(seed)
    draws = np.zeros(replicates)
    total = 0
    for _, g in runs.groupby("scenario_id", sort=True):
        x = g[column].dropna().to_numpy()
        if len(x) < 10:
            return {
                "estimate": None,
                "ci95": None,
                "reason": "insufficient runs in stratum",
            }
        for i in range(replicates):
            draws[i] += rng.choice(x, len(x), replace=True).sum()
        total += len(x)
    return {
        "estimate": float(runs[column].mean()),
        "ci95": np.quantile(draws / total, [0.025, 0.975]).tolist(),
        "valid_runs": total,
        "excluded_runs": int(runs[column].isna().sum()),
        "replicates": replicates,
    }


def contrast(left, right, seed: int, replicates: int = 2000) -> dict:
    a = np.asarray(left, dtype=float)
    a = a[np.isfinite(a)]
    b = np.asarray(right, dtype=float)
    b = b[np.isfinite(b)]
    if min(len(a), len(b)) < 10:
        return {"difference_minutes": None, "ci95": None, "reason": "insufficient runs"}
    rng = np.random.default_rng(seed)
    d = np.array(
        [
            rng.choice(a, len(a), replace=True).mean()
            - rng.choice(b, len(b), replace=True).mean()
            for _ in range(replicates)
        ]
    )
    return {
        "difference_minutes": float(a.mean() - b.mean()),
        "ci95": np.quantile(d, [0.025, 0.975]).tolist(),
        "runs": [len(a), len(b)],
        "replicates": replicates,
    }
