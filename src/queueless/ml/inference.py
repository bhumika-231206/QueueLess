"""Explicitly trusted local replay and inference measurements."""

import time
from pathlib import Path

import joblib
import numpy as np

from queueless.data.serialization import read_json, write_json
from queueless.ml.access import load
from queueless.ml.artifacts import predict_artifact
from queueless.ml.contracts import numerical_digest
from queueless.ml.diagnostics import latency
from queueless.ml.features import RAW


def replay(output: Path, trusted_local: bool):
    if not trusted_local:
        raise ValueError("explicit trusted-local authorization required")
    frame = load("validation")
    X = frame.loc[:, RAW]
    original = np.load(output / "validation_predictions.npz")
    receipts = {}
    baseline = predict_artifact(
        output / "models/baselines.joblib", frame, trusted_local=True
    )
    for name, values in baseline.items():
        receipts[name] = bool(np.array_equal(values, original[name], equal_nan=True))
    for name in ("linear", "ridge", "forest", "xgboost"):
        values = predict_artifact(
            output / f"models/{name}.joblib", X, trusted_local=True
        )
        receipts[name] = bool(np.array_equal(values, original[name], equal_nan=True))
    secondary = np.load(output / "secondary_predictions.npz")
    probability_values = []
    for name in secondary.files:
        values = predict_artifact(
            output / f"models/{name}.joblib", X, trusted_local=True
        )
        receipts[name] = bool(np.array_equal(values, secondary[name], equal_nan=True))
        if name.startswith("service_within_"):
            probability_values.append((int(name.rsplit("_", 1)[1]), values))
    if not all(receipts.values()):
        raise AssertionError(f"artifact replay mismatch: {receipts}")
    results = read_json(output / "results.json")
    result_digest = numerical_digest(results)
    if result_digest != read_json(output / "result_digest.json")["sha256"]:
        raise ValueError("result digest mismatch")
    ordered = [v for _, v in sorted(probability_values)]
    violations = int(((ordered[0] > ordered[1]) | (ordered[1] > ordered[2])).sum())
    value = {
        "all_predictions_exact": True,
        "model_receipts": receipts,
        "validation_rows": len(frame),
        "numerical_digest": result_digest,
        "independent_probability_horizon_crossings": violations,
    }
    write_json(output / "replay.json", value)
    return value


def benchmark(output: Path, trusted_local: bool):
    if not trusted_local:
        raise ValueError("explicit trusted-local authorization required")
    X = load("validation").loc[:, RAW]
    result = {}
    for name in ("linear", "ridge", "forest", "xgboost"):
        path = output / f"models/{name}.joblib"
        # Hash-checked loader is used once before timing local reloads.
        predict_artifact(path, X.iloc[:1], trusted_local=True)
        start = time.perf_counter()
        model = joblib.load(path)
        model.predict(X.iloc[:1])
        load_first = (time.perf_counter() - start) * 1000
        result[name] = {
            "artifact_reload_and_first_prediction_ms": load_first,
            "warm": latency(model, X),
        }
    write_json(output / "latency.json", result)
    return result
