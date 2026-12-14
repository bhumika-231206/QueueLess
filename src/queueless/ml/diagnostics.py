"""Predeclared diagnostics; no tuning from validation diagnostics."""

import time

import numpy as np

from queueless.evaluation.comparison import score
from queueless.ml.contracts import bounded
from queueless.ml.features import raw_features


def perturb(frame, group: str, rng):
    result = raw_features(frame)
    names = (
        ["queue", "active", "busy"]
        if group == "queue_and_capacity"
        else ["minute_of_day"]
    )
    order = rng.permutation(len(result))
    result.loc[:, names] = result.iloc[order][names].to_numpy()
    raw_features(result)
    return result


def permutation(model, frame, actual, seed, repeats=5):
    base = score(actual, bounded(model.predict(frame), 15)[0])["mae"]
    rng = np.random.default_rng(seed)
    result = {}
    for group in ("queue_and_capacity", "time"):
        changes = []
        for _ in range(repeats):
            x = perturb(frame, group, rng)
            changes.append(
                score(actual, bounded(model.predict(x), 15)[0])["mae"] - base
            )
        result[group] = {
            "mae_increases": changes,
            "mean_increase": float(np.mean(changes)),
            "interpretation": "joint permutation; derived features recomputed",
        }
    return result


def coefficients(model, X):
    names = list(model.named_steps["arrival"].transform(X.iloc[:1]).columns)
    values = model.named_steps["model"].coef_
    return {
        "standardized_coefficients": dict(zip(names, map(float, values), strict=True)),
        "intercept": float(model.named_steps["model"].intercept_),
    }


def latency(model, X):
    measurements = {}
    for name, data, repeats in (
        ("single", X.iloc[:1], 100),
        ("batch_1024", X.iloc[:1024], 20),
    ):
        start = time.perf_counter()
        model.predict(data)
        cold = (time.perf_counter() - start) * 1000
        times = []
        for _ in range(repeats):
            start = time.perf_counter()
            model.predict(data)
            times.append((time.perf_counter() - start) * 1000)
        measurements[name] = {
            "rows": len(data),
            "first_call_ms": cold,
            "warm_median_ms": float(np.median(times)),
            "warm_p95_ms": float(np.quantile(times, 0.95)),
        }
    return measurements


def residuals(frame, actual, predicted):
    y, p = np.asarray(actual, float), np.asarray(predicted, float)
    result = {}
    for band in range(48):
        mask = (frame.minute_of_day // 30 == band).to_numpy()
        if mask.any():
            result[str(band)] = score(y[mask], p[mask])
    return result
