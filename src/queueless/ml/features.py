"""Versioned arrival-only derivatives, independent of target and provenance."""

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

RAW = ("queue", "active", "busy", "minute_of_day")
NUMERIC = (
    "queue",
    "active",
    "busy",
    "idle",
    "time_sin",
    "time_cos",
    "queue_per_active",
    "busy_per_active",
)
COLUMNS = NUMERIC + tuple(f"{n}_missing" for n in NUMERIC) + ("zero_capacity",)
FEATURE_VERSION = "arrival_ml_v1"


def raw_features(frame: pd.DataFrame) -> pd.DataFrame:
    x = frame.loc[:, RAW].astype(float).copy()
    for name in RAW[:3]:
        values = x[name].dropna()
        if ((values < 0) | (values % 1 != 0) | ~np.isfinite(values)).any():
            raise ValueError(f"invalid measurement: {name}")
    if (x.busy.notna() & (x.active.isna() | (x.busy > x.active))).any():
        raise ValueError("busy count requires known sufficient active capacity")
    if ((x.minute_of_day.dropna() < 0) | (x.minute_of_day.dropna() >= 1440)).any():
        raise ValueError("invalid UTC minute of day")
    if np.isinf(x.to_numpy()).any():
        raise ValueError("infinite arrival feature")
    return x


class ArrivalTransformer(TransformerMixin, BaseEstimator):
    def __init__(self, ablation: str | None = None):
        self.ablation = ablation

    def fit(self, X, y=None):
        raw_features(X)
        return self

    def transform(self, X):
        x = raw_features(X)
        result = x.loc[:, ["queue", "active", "busy"]].copy()
        result["idle"] = x.active - x.busy
        result["time_sin"] = np.sin(x.minute_of_day * 2 * np.pi / 1440)
        result["time_cos"] = np.cos(x.minute_of_day * 2 * np.pi / 1440)
        denominator = x.active.where(x.active > 0)
        result["queue_per_active"] = x.queue / denominator
        result["busy_per_active"] = x.busy / denominator
        for name in NUMERIC:
            result[f"{name}_missing"] = result[name].isna().astype(float)
        result["zero_capacity"] = (x.active == 0).astype(float)
        groups = {
            "queue": ("queue", "queue_per_active"),
            "counters": (
                "active",
                "busy",
                "idle",
                "queue_per_active",
                "busy_per_active",
                "zero_capacity",
            ),
            "time": ("time_sin", "time_cos"),
            "ratios": ("queue_per_active", "busy_per_active"),
        }
        if self.ablation is not None:
            if self.ablation not in groups:
                raise ValueError("unknown ablation")
            removed = set(groups[self.ablation])
            removed |= {f"{n}_missing" for n in removed}
            result = result.drop(columns=list(removed), errors="ignore")
        return result
