"""Frozen configuration, prediction semantics and experiment budget."""

import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from queueless.analysis.contracts import ROOT
from queueless.data.serialization import digest, read_json
from queueless.ml.features import COLUMNS, FEATURE_VERSION

CONFIG_PATH = ROOT / "configs/training/phase3b_v1.json"


def config(path: Path = CONFIG_PATH) -> dict:
    value = read_json(path)
    expected = {"linear": 1, "ridge": 4, "forest": 4, "xgboost": 6}
    counts = {f: sum(c["family"] == f for c in value["candidates"]) for f in expected}
    if counts != expected or value["folds"] != 5 or value["threads"] > 2:
        raise ValueError("unapproved search or CPU configuration")
    return value


def feature_identity() -> str:
    return digest({"version": FEATURE_VERSION, "columns": COLUMNS})


def numerical_digest(results: dict) -> str:
    def clean(value):
        if isinstance(value, dict):
            return {
                k: clean(v)
                for k, v in value.items()
                if k not in ("artifact", "artifacts", "protocol_digest")
            }
        if isinstance(value, list):
            return [clean(v) for v in value]
        return value

    return digest(clean(results))


def bounded(raw, horizon: float | None):
    values = np.asarray(raw, dtype=float)
    if not np.isfinite(values).all():
        raise ValueError("nonfinite model predictions")
    result = np.maximum(values, 0) if horizon is None else np.clip(values, 0, horizon)
    return result, float(np.mean(result != values)) if len(values) else 0.0


@dataclass
class Budget:
    seconds: float
    start: float = 0.0

    def __post_init__(self):
        self.start = time.monotonic()

    def check(self, stage: str) -> None:
        if time.monotonic() - self.start >= self.seconds:
            raise TimeoutError(f"experiment budget exhausted before {stage}")
