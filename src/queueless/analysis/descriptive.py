"""Explicit conditional descriptive estimands and missingness."""

import numpy as np
import pandas as pd
from scipy.stats import skew


def summarize(values) -> dict:
    x = np.asarray(values, dtype=float)
    missing = int(np.isnan(x).sum())
    x = x[np.isfinite(x)]
    n = len(x)
    if not n:
        return {
            "n": 0,
            "missing": missing,
            **{
                k: None
                for k in (
                    "mean",
                    "median",
                    "sd",
                    "iqr",
                    "p90",
                    "p95",
                    "p99",
                    "skewness",
                    "min",
                    "max",
                    "zero_fraction",
                )
            },
        }
    q = np.quantile(x, [0.25, 0.5, 0.75, 0.9, 0.95, 0.99], method="linear")
    return {
        "n": n,
        "missing": missing,
        "mean": float(x.mean()),
        "median": float(q[1]),
        "sd": float(x.std(ddof=1)) if n > 1 else None,
        "iqr": float(q[2] - q[0]),
        "p90": float(q[3]),
        "p95": float(q[4]),
        "p99": float(q[5]) if n >= 100 else None,
        "skewness": float(skew(x, bias=False)) if n >= 3 and np.ptp(x) > 0 else None,
        "min": float(x.min()),
        "max": float(x.max()),
        "zero_fraction": float(np.mean(x == 0)),
    }


def availability(frame: pd.DataFrame) -> dict:
    n = len(frame)
    counts = {
        k: int((frame.status == k).sum())
        for k in ("completed", "waiting", "in_service", "abandoned", "unknown")
    }
    counts["known_waits"] = int(frame.wait.notna().sum())
    return {
        "rows": n,
        "counts": counts,
        "percent": {k: 100 * v / n if n else None for k, v in counts.items()},
        "missing": {k: int(v) for k, v in frame.isna().sum().items()},
    }


def describe(frame: pd.DataFrame) -> dict:
    known = frame.wait.notna()
    zeros = int((frame.wait == 0).sum())
    return {
        "availability": availability(frame),
        "wait": summarize(frame.wait),
        "completed_service": summarize(frame.service),
        "all_arrival_zero_wait_bounds": [
            zeros / len(frame),
            (zeros + int((~known).sum())) / len(frame),
        ]
        if len(frame)
        else [None, None],
    }
