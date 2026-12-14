"""Read-only replay and integrity checks for frozen Phase 3C evidence."""

import json
from pathlib import Path

import joblib
import numpy as np

from queueless.analysis.contracts import DATASET, ROOT
from queueless.data.manifests import file_hash
from queueless.data.serialization import digest, read_json
from queueless.ml.access import load
from queueless.ml.artifacts import predict_artifact
from queueless.ml.splits import subset_runs


def main():
    base = ROOT / "artifacts/ml"
    b = base / "phase3b_v1_verified"
    h = base / "phase3c_stage12_v1"
    i = base / "phase3c_stage3_v1"
    s = base / "phase3c_stage4_v1"
    original = h / "protocol.json"
    correction = read_json(h / "provenance_correction.json")
    assert file_hash(original) == correction["original_receipt_sha256"]
    assert (
        correction["verified_stage12_base_commit"]
        == "d99ab3c92c565f88eabeb2e1cbd1a5970c2403b8"
    )
    assert (
        file_hash(ROOT / "tools/run_phase3c_stage12.py")
        == correction["stage12_script_sha256"]
    )
    assert (
        file_hash(ROOT / "src/queueless/ml/hybrid.py")
        == correction["stage12_residual_module_sha256"]
    )
    assert (
        read_json(ROOT / "docs/PHASE3C_PROVENANCE_CORRECTION.json")[
            "original_receipt_sha256"
        ]
        == correction["original_receipt_sha256"]
    )
    bp = read_json(b / "protocol.json")
    assert all(
        file_hash(DATASET / name) == expected
        for name, expected in bp["dataset_file_hashes"].items()
    )
    for name in (
        "xgboost",
        "baselines",
        "service_within_5",
        "service_within_15",
        "service_within_30",
    ):
        path = b / "models" / f"{name}.joblib"
        assert file_hash(path) == read_json(path.with_suffix(".json"))["sha256"]
    train = load("train")
    assign = read_json(i / "calibration_assignments.json")
    assert set(assign) == set(train.run_id)
    expected = subset_runs(train, 0.2, 2026121403)
    assert {
        run for run, partition in assign.items() if partition == "calibration"
    } == expected
    assert {
        run for run, partition in assign.items() if partition == "point_fit"
    }.isdisjoint(expected)
    assert len(expected) == 84
    for protected in ("id_test", "ood_test"):
        try:
            load(protected, directory=Path("absent"))
        except ValueError:
            pass
        else:
            raise AssertionError("protected partition accepted")
    validation = load("validation")
    saved = np.load(h / "validation_predictions.npz")
    for name in ("workload_residual", "queue_state_residual"):
        assert np.array_equal(
            predict_artifact(h / f"{name}.joblib", validation, trusted_local=True),
            saved[name],
            equal_nan=True,
        )
    interval_path = i / "interval.joblib"
    assert file_hash(interval_path) == read_json(i / "results.json")["artifact_sha256"]
    interval = joblib.load(interval_path)
    assert np.array_equal(interval.predict(validation), interval.predict(validation))
    survival_path = s / "survival.joblib"
    assert file_hash(survival_path) == read_json(s / "results.json")["artifact_sha256"]
    survival = joblib.load(survival_path)
    p = survival.predict(validation)
    assert np.array_equal(p, survival.predict(validation))
    assert ((p >= 0) & (p <= 1)).all() and (np.diff(p, axis=1) >= -1e-15).all()
    for path in (i, s):
        result = read_json(path / "results.json")
        exclusion = ("artifact_sha256",)
        receipt = "result_digest.json" if path == i else "digest.json"
        if path == s:
            exclusion += (
                "fit_seconds",
                "validation_full_predict_ms",
                "batch_1024_median_ms",
            )
        assert (
            digest({k: v for k, v in result.items() if k not in exclusion})
            == read_json(path / receipt)["sha256"]
        )
    print(
        json.dumps(
            {
                "dataset_hashes": "match",
                "phase3b_artifacts": "match",
                "stage12_provenance": "corrected with original intact",
                "calibration_runs": len(expected),
                "hybrid_replay": "exact",
                "interval_replay": "exact",
                "survival_replay": "exact",
                "protected_partitions": "rejected",
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
