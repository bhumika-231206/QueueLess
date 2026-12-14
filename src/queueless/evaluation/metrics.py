"""Regression and binary metrics with explicit target/prediction coverage."""

import numpy as np
import pandas as pd


def regression(actual, predicted) -> dict:
    y = np.asarray(actual, dtype=float)
    p = np.asarray(predicted, dtype=float)
    ok = np.isfinite(y) & np.isfinite(p)
    err = p[ok] - y[ok]
    if not len(err):
        return {
            k: None
            for k in (
                "n",
                "mae",
                "rmse",
                "median_absolute_error",
                "bias",
                "p90_absolute_error",
                "target_coverage",
                "prediction_coverage",
            )
        }
    return {
        "n": int(ok.sum()),
        "mae": float(np.mean(np.abs(err))),
        "rmse": float(np.sqrt(np.mean(err**2))),
        "median_absolute_error": float(np.median(np.abs(err))),
        "bias": float(np.mean(err)),
        "p90_absolute_error": float(np.quantile(np.abs(err), 0.9, method="linear")),
        "target_coverage": float(np.isfinite(y).mean()),
        "prediction_coverage": float(
            (np.isfinite(p) & np.isfinite(y)).sum() / max(np.isfinite(y).sum(), 1)
        ),
    }


def binary(actual, probability) -> dict:
    y = pd.to_numeric(pd.Series(actual), errors="coerce").to_numpy(
        dtype=float, na_value=np.nan
    )
    p = np.asarray(probability, dtype=float)
    source_count = int(np.isfinite(y).sum())
    ok = np.isfinite(y) & np.isfinite(p)
    y = y[ok]
    p = p[ok]
    if not len(y):
        return {
            "n": 0,
            "brier": None,
            "mean_prediction": None,
            "event_rate": None,
            "coverage": 0.0,
        }
    if np.any((y < 0) | (y > 1) | (p < 0) | (p > 1)):
        raise ValueError("binary values/probabilities must be in [0,1]")
    return {
        "n": len(y),
        "brier": float(np.mean((p - y) ** 2)),
        "mean_prediction": float(p.mean()),
        "event_rate": float(y.mean()),
        "coverage": float(len(y) / max(source_count, 1)),
    }


def paired_run_bootstrap(
    actual, first, second, run_ids, strata, *, seed=2026121502, replicates=2000
) -> dict:
    """Paired whole-run bootstrap of MAE(first)-MAE(second), stratified by scenario."""
    frame = pd.DataFrame(
        {
            "actual": np.asarray(actual, dtype=float),
            "first": np.asarray(first, dtype=float),
            "second": np.asarray(second, dtype=float),
            "run": np.asarray(run_ids),
            "stratum": np.asarray(strata),
        }
    )
    frame = frame.replace([np.inf, -np.inf], np.nan)
    frame = frame.dropna(subset=["actual", "first", "second"])
    if frame.empty:
        return {"n_runs": 0, "estimate": None, "lower": None, "upper": None}
    runs = frame.groupby(["stratum", "run"], sort=True)
    summaries = []
    for (stratum, run), rows in runs:
        summaries.append(
            (
                stratum,
                run,
                float(np.mean(np.abs(rows["first"] - rows["actual"]))),
                float(np.mean(np.abs(rows["second"] - rows["actual"]))),
            )
        )
    summary = pd.DataFrame(summaries, columns=["stratum", "run", "a", "b"])
    strata_runs = [g for _, g in summary.groupby("stratum", sort=True)]
    point = float((summary.a - summary.b).mean())
    rng = np.random.default_rng(seed)
    draws = np.empty(replicates)
    for i in range(replicates):
        sampled = []
        for group in strata_runs:
            indexes = rng.integers(0, len(group), len(group))
            sampled.append(group.iloc[indexes])
        sample = pd.concat(sampled, ignore_index=True)
        draws[i] = np.average(sample.a - sample.b)
    low, high = np.quantile(draws, [0.025, 0.975], method="linear")
    return {
        "n_runs": int(len(summary)),
        "replicates": replicates,
        "seed": seed,
        "estimate_mae_difference": point,
        "confidence_interval_95": [float(low), float(high)],
    }
