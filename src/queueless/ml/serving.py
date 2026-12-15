"""Verified, frozen research model adapter independent of HTTP and storage."""

import json
from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from xgboost import XGBRegressor

from queueless.data.manifests import file_hash
from queueless.ml.contracts import bounded, feature_identity
from queueless.ml.features import COLUMNS, FEATURE_VERSION, RAW, ArrivalTransformer
from queueless.ml.intervals import RestrictedInterval
from queueless.ml.survival import DiscreteSurvival

ROOT = Path(__file__).resolve().parents[3]
PROTOCOL_SHA256 = "8486aced37f4eb2ce18497f32871e29f3b8b0b8951d4493b1a1e1c5ae1547ff9"
EXPECTED_HASHES = {
    "xgboost": "3b4d6cabbd25040a057f95e5bae417be784459e2220234ac6cffd9c3ddbc03b0",
    "interval_point_and_bounds": "c6fedb3193b169bb4155da1ddb0d02d3bd611ec9a4137fdaa20c47ddb88dd4b9",
    "coherent": "db3781d1c8cba3f2336e5db9eaed0b0e4a9897294507c79dd924d55c913ed010",
}
ARTIFACTS = {
    "xgboost": "phase3b_v1_verified/models/xgboost.joblib",
    "interval_point_and_bounds": "phase3c_stage3_v1/interval.joblib",
    "coherent": "phase3c_stage4_v1/survival.joblib",
}


class ArtifactUnavailableError(RuntimeError):
    """Frozen models cannot be safely served."""


def verify_trusted_file(root: Path, relative: str, expected_sha256: str) -> Path:
    """Verify a fixed path under a trusted root before any deserialization."""
    candidate = Path(relative)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise ArtifactUnavailableError("invalid trusted artifact location")
    try:
        base = root.resolve(strict=True)
        path = (base / candidate).resolve(strict=True)
        if not path.is_relative_to(base) or not path.is_file():
            raise ArtifactUnavailableError("artifact outside trusted directory")
        if file_hash(path) != expected_sha256:
            raise ArtifactUnavailableError("frozen artifact checksum mismatch")
    except (OSError, ValueError) as exc:
        raise ArtifactUnavailableError("frozen artifact unavailable") from exc
    return path


def _read_metadata(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ArtifactUnavailableError("artifact metadata unavailable") from exc


def _pipeline_compatible(model: object) -> bool:
    return (
        isinstance(model, Pipeline)
        and isinstance(model.named_steps.get("arrival"), ArrivalTransformer)
        and model.named_steps["arrival"].ablation is None
    )


def _verify_metadata(root: Path) -> None:
    protocol = root / "configs/evaluation/phase3d_v1.json"
    if not protocol.is_file() or file_hash(protocol) != PROTOCOL_SHA256:
        raise ArtifactUnavailableError("frozen protocol unavailable")
    frozen = _read_metadata(protocol)
    if (
        frozen.get("preselected_point_candidate") != "xgboost"
        or frozen.get("feature_digest") != feature_identity()
        or any(
            frozen.get("candidate_artifact_sha256", {}).get(key) != expected
            for key, expected in EXPECTED_HASHES.items()
        )
    ):
        raise ArtifactUnavailableError("frozen protocol incompatible")
    xgb = _read_metadata(root / "artifacts/ml/phase3b_v1_verified/models/xgboost.json")
    if (
        xgb.get("sha256") != EXPECTED_HASHES["xgboost"]
        or xgb.get("feature_digest") != feature_identity()
        or xgb.get("feature_columns") != list(COLUMNS)
        or xgb.get("configuration", {}).get("feature_version") != FEATURE_VERSION
        or xgb.get("configuration", {}).get("target_version") != "restricted_wait_v1"
        or xgb.get("horizon_minutes") != 15
        or xgb.get("binary") is not False
    ):
        raise ArtifactUnavailableError("point model metadata incompatible")
    for stage, key in (("stage3", "interval_point_and_bounds"), ("stage4", "coherent")):
        folder = "phase3c_stage3_v1" if stage == "stage3" else "phase3c_stage4_v1"
        base = root / "artifacts/ml" / folder
        receipt = _read_metadata(base / "results.json")
        stage_protocol = _read_metadata(base / "protocol.json")
        if (
            receipt.get("artifact_sha256") != EXPECTED_HASHES[key]
            or stage_protocol.get("feature_digest") != feature_identity()
            or stage_protocol.get("dataset_digest")
            != frozen.get("dataset_logical_digest")
        ):
            raise ArtifactUnavailableError("research model metadata incompatible")


@dataclass(frozen=True, slots=True)
class FrozenModels:
    point: Pipeline
    interval: RestrictedInterval
    survival: DiscreteSurvival

    def predict(
        self, frame: pd.DataFrame
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray | None]:
        raw = frame.loc[:, RAW]
        point = bounded(self.point.predict(raw), 15)[0]
        interval_point = bounded(self.interval.point_model.predict(raw), 15)[0]
        bounds = np.column_stack(
            (
                np.maximum(0, interval_point - self.interval.radius),
                np.minimum(15, interval_point + self.interval.radius),
            )
        )
        try:
            probability_output = self.survival.predict(raw)
            probabilities = (
                None
                if probability_output is None
                else np.asarray(probability_output, dtype=float)
            )
        except (ValueError, TypeError, ArithmeticError):
            probabilities = None
        n = len(frame)
        if (
            point.shape != (n,)
            or interval_point.shape != (n,)
            or bounds.shape != (n, 2)
            or not np.isfinite(bounds).all()
            or ((bounds < 0) | (bounds > 15)).any()
            or (bounds[:, 0] > interval_point).any()
            or (interval_point > bounds[:, 1]).any()
        ):
            raise ValueError("invalid frozen model output")
        if probabilities is not None and probabilities.shape != (n, 3):
            probabilities = None
        return point, interval_point, bounds, probabilities


def load_frozen_models(root: Path = ROOT) -> FrozenModels:
    """Load the three fixed artifacts once after source, path and metadata checks."""
    _verify_metadata(root)
    artifact_root = root / "artifacts/ml"
    paths = {
        key: verify_trusted_file(artifact_root, ARTIFACTS[key], expected)
        for key, expected in EXPECTED_HASHES.items()
    }
    try:
        point = joblib.load(paths["xgboost"])
        interval = joblib.load(paths["interval_point_and_bounds"])
        survival = joblib.load(paths["coherent"])
    except Exception as exc:
        raise ArtifactUnavailableError("frozen artifact cannot be loaded") from exc
    if (
        not _pipeline_compatible(point)
        or not isinstance(point.named_steps.get("model"), XGBRegressor)
        or not isinstance(interval, RestrictedInterval)
        or not _pipeline_compatible(interval.point_model)
        or not isinstance(survival, DiscreteSurvival)
        or len(survival.models) != 3
        or not all(_pipeline_compatible(model) for model in survival.models)
    ):
        raise ArtifactUnavailableError("frozen model structure incompatible")
    return FrozenModels(point, interval, survival)
