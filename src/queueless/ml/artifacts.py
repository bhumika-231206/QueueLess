"""Trusted-local model persistence and deterministic numerical receipts."""

from pathlib import Path

import joblib
import numpy as np

from queueless.data.manifests import file_hash
from queueless.data.serialization import write_json
from queueless.ml.contracts import bounded
from queueless.ml.pipelines import probability


def save_verified(
    model, X, path: Path, metadata: dict, horizon=15, binary=False
) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    reference = probability(model, X) if binary else model.predict(X)
    joblib.dump(model, path, compress=3)
    restored = joblib.load(path)  # Only the file just created locally is trusted.
    actual = probability(restored, X) if binary else restored.predict(X)
    if isinstance(reference, tuple):
        equal = reference[1] == actual[1] and all(
            np.array_equal(reference[0][k], actual[0][k], equal_nan=True)
            for k in reference[0]
        )
    else:
        equal = bool(np.array_equal(reference, actual, equal_nan=True))
    if not equal:
        raise AssertionError("artifact reload prediction mismatch")
    native = None
    if hasattr(model, "named_steps") and hasattr(
        model.named_steps["model"], "save_model"
    ):
        native = path.with_suffix(".ubj")
        model.named_steps["model"].save_model(native)
    receipt = {
        "path": path.name,
        "sha256": file_hash(path),
        "reload_equal": equal,
        "rows_checked": len(X),
        "horizon_minutes": horizon,
        "binary": binary,
        "native_xgboost_sha256": file_hash(native) if native else None,
    }
    write_json(path.with_suffix(".json"), metadata | receipt)
    return receipt


def predict_artifact(path: Path, X, *, trusted_local: bool = False):
    if not trusted_local:
        raise ValueError(
            "joblib artifacts require explicit trusted-local authorization"
        )
    from queueless.data.serialization import read_json

    metadata = read_json(path.with_suffix(".json"))
    if file_hash(path) != metadata["sha256"]:
        raise ValueError("artifact checksum mismatch")
    model = joblib.load(path)
    if metadata["binary"]:
        return probability(model, X)
    prediction = model.predict(X)
    if isinstance(prediction, tuple):
        return prediction[0]
    return bounded(prediction, metadata["horizon_minutes"])[0]
