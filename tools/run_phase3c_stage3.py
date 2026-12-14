"""Run one frozen group split interval experiment and provenance correction."""

import json
import subprocess

import joblib
import numpy as np

from queueless.analysis.access import identity
from queueless.analysis.contracts import ROOT
from queueless.data.manifests import file_hash
from queueless.data.serialization import digest, read_json, write_json
from queueless.evaluation.targets import construct
from queueless.ml.access import load
from queueless.ml.contracts import feature_identity
from queueless.ml.features import RAW
from queueless.ml.intervals import RestrictedInterval, conformal_radius
from queueless.ml.pipelines import pipeline
from queueless.ml.splits import subset_runs


def correct_provenance():
    directory = ROOT / "artifacts/ml/phase3c_stage12_v1"
    original = directory / "protocol.json"
    raw_hash = file_hash(original)
    prior = read_json(original)
    if prior["source_revision"] != "cfb7f829da64d483e0bb388dde4bbb9bad45d515":
        raise ValueError("unexpected original provenance")
    correction = {
        "version": "stage12-provenance-correction-v1",
        "original_receipt_sha256": raw_hash,
        "original_receipt_unchanged": True,
        "incorrect_field": "source_revision",
        "recorded_value": prior["source_revision"],
        "field_meaning": "inherited Phase 3B source revision; not Stage 1-2 base commit",
        "verified_stage12_base_commit": "d99ab3c92c565f88eabeb2e1cbd1a5970c2403b8",
        "stage12_script_sha256": file_hash(ROOT / "tools/run_phase3c_stage12.py"),
        "stage12_residual_module_sha256": file_hash(
            ROOT / "src/queueless/ml/hybrid.py"
        ),
        "repair_method": "append-only sidecar; no model fitting or original receipt edit",
    }
    if (directory / "provenance_correction.json").exists():
        raise ValueError("provenance correction already exists")
    write_json(directory / "provenance_correction.json", correction)
    if file_hash(original) != raw_hash:
        raise AssertionError("original receipt changed")
    return correction


def intervals_report(frame, bounds):
    y = frame.y15.to_numpy(float)
    eligible = np.isfinite(y)
    covered = (y >= bounds[:, 0]) & (y <= bounds[:, 1])
    width = bounds[:, 1] - bounds[:, 0]
    masks = {
        "all": np.ones(len(frame), bool),
        "queue_empty": (frame.queue == 0).to_numpy(),
        "queue_1_2": frame.queue.between(1, 2).to_numpy(),
        "queue_3_plus": (frame.queue >= 3).to_numpy(),
        "zero_capacity": (frame.active == 0).to_numpy(),
        "one_counter": (frame.active == 1).to_numpy(),
        "two_plus_counters": (frame.active >= 2).to_numpy(),
        "missing_capacity": frame.active.isna().to_numpy(),
    }
    return {
        name: {
            "n": int((eligible & mask).sum()),
            "coverage": float(covered[eligible & mask].mean())
            if (eligible & mask).any()
            else None,
            "mean_width_minutes": float(width[eligible & mask].mean())
            if (eligible & mask).any()
            else None,
        }
        for name, mask in masks.items()
    }


def main():
    correction = correct_provenance()
    config_path = ROOT / "configs/training/phase3c_stage3_v1.json"
    cfg = read_json(config_path)
    output = ROOT / cfg["output"]
    output.mkdir(parents=True, exist_ok=True)
    if (output / "protocol.json").exists():
        raise ValueError("refuse to overwrite experiment")
    prior = read_json(ROOT / "artifacts/ml/phase3b_v1_verified/protocol.json")
    manifest = identity()
    if (
        manifest["logical_digest"] != prior["dataset_logical_digest"]
        or feature_identity() != prior["feature_digest"]
    ):
        raise ValueError("dataset or features changed")
    candidate = next(
        c
        for c in prior["configuration"]["candidates"]
        if c["id"] == cfg["point_candidate"]
    )
    train = construct(load("train")).reset_index(drop=True)
    cal_runs = subset_runs(train, cfg["calibration_run_fraction"], cfg["split_seed"])
    is_cal = train.run_id.isin(cal_runs).to_numpy()
    if not cal_runs or len(cal_runs) >= train.run_id.nunique():
        raise ValueError("invalid calibration split")
    assignment = {
        r: ("calibration" if r in cal_runs else "point_fit")
        for r in sorted(train.run_id.unique())
    }
    protocol = {
        "configuration": cfg,
        "config_sha256": file_hash(config_path),
        "dataset_digest": manifest["logical_digest"],
        "feature_digest": feature_identity(),
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, cwd=ROOT
        ).strip(),
        "candidate": candidate,
        "assignment_digest": digest(assignment),
        "stage12_correction_sha256": file_hash(
            ROOT / "artifacts/ml/phase3c_stage12_v1/provenance_correction.json"
        ),
    }
    write_json(output / "protocol.json", protocol)
    write_json(output / "calibration_assignments.json", assignment)
    fit_mask = ~is_cal & np.isfinite(train.y15.to_numpy(float))
    cal_mask = is_cal & np.isfinite(train.y15.to_numpy(float))
    point = pipeline(candidate, cfg["split_seed"]).fit(
        train.loc[fit_mask, RAW], train.loc[fit_mask, "y15"]
    )
    cal_point = np.clip(point.predict(train.loc[cal_mask, RAW]), 0, 15)
    radius = conformal_radius(
        train.loc[cal_mask, "y15"], cal_point, cfg["nominal_coverage"]
    )
    model = RestrictedInterval(point, radius)
    validation = construct(load("validation")).reset_index(drop=True)
    bounds = model.predict(validation)
    path = output / "interval.joblib"
    joblib.dump(model, path, compress=3)
    if not np.array_equal(joblib.load(path).predict(validation), bounds):
        raise AssertionError("interval artifact reload mismatch")
    result = {
        "radius_minutes": radius,
        "point_fit_runs": int(train.loc[~is_cal, "run_id"].nunique()),
        "calibration_runs": len(cal_runs),
        "point_fit_scoreable": int(fit_mask.sum()),
        "calibration_scoreable": int(cal_mask.sum()),
        "validation": intervals_report(validation, bounds),
        "artifact_sha256": file_hash(path),
        "reload_equal": True,
        "protocol_digest": digest(protocol),
        "correction": correction,
    }
    write_json(output / "results.json", result)
    write_json(
        output / "result_digest.json",
        {"sha256": digest({k: v for k, v in result.items() if k != "artifact_sha256"})},
    )
    print(
        json.dumps(
            {
                "radius_minutes": radius,
                "fit_runs": result["point_fit_runs"],
                "calibration_runs": result["calibration_runs"],
                "validation": result["validation"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
