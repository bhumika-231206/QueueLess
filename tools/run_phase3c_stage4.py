"""Fit and evaluate one frozen coherent-horizon model on development data."""

import json
import time

import joblib
import numpy as np
import pandas as pd

from queueless.analysis.access import identity
from queueless.analysis.contracts import ROOT
from queueless.data.manifests import file_hash
from queueless.data.serialization import digest, read_json, write_json
from queueless.evaluation.comparison import probability_report
from queueless.evaluation.targets import construct
from queueless.ml.access import load
from queueless.ml.survival import INTERVALS, DiscreteSurvival, risk_set


def metrics(frame, actual, prediction):
    y = np.asarray(actual, float)
    eligible = np.isfinite(y)
    runs = []
    for _, group in frame.loc[eligible].groupby("run_id", sort=True):
        idx = group.index.to_numpy()
        runs.append(float(np.mean((prediction[idx] - y[idx]) ** 2)))
    return {
        "customer_weighted": probability_report(y, prediction),
        "equal_run_brier": float(np.mean(runs)) if runs else None,
        "target_coverage": float(eligible.mean()),
        "prediction_coverage": float(np.isfinite(prediction[eligible]).mean())
        if eligible.any()
        else None,
        "scoreable": int(eligible.sum()),
        "excluded": int((~eligible).sum()),
        "runs": len(runs),
    }


def main():
    cfg_path = ROOT / "configs/training/phase3c_stage4_v1.json"
    cfg = read_json(cfg_path)
    output = ROOT / cfg["output"]
    if output.exists():
        raise ValueError("refuse to overwrite Stage 4 output")
    prior = ROOT / cfg["control"]
    source = read_json(prior / "protocol.json")
    if identity()["logical_digest"] != source["dataset_logical_digest"]:
        raise ValueError("dataset identity mismatch")
    protocol = {
        "configuration": cfg,
        "configuration_sha256": file_hash(cfg_path),
        "dataset_digest": source["dataset_logical_digest"],
        "feature_digest": source["feature_digest"],
        "base_revision": "d99ab3c92c565f88eabeb2e1cbd1a5970c2403b8",
    }
    output.mkdir(parents=True)
    write_json(output / "protocol.json", protocol)
    train = construct(load("train")).reset_index(drop=True)
    start = time.perf_counter()
    model = DiscreteSurvival(cfg["seed"]).fit(train)
    fit_seconds = time.perf_counter() - start
    validation = construct(load("validation")).reset_index(drop=True)
    start = time.perf_counter()
    coherent = model.predict(validation)
    first_ms = (time.perf_counter() - start) * 1000
    samples = []
    for _ in range(20):
        start = time.perf_counter()
        model.predict(validation.iloc[:1024])
        samples.append((time.perf_counter() - start) * 1000)
    stored = np.load(prior / "secondary_predictions.npz")
    old = np.column_stack([stored[f"service_within_{right}"] for _, right in INTERVALS])
    if len(old) != len(validation):
        raise ValueError("control row count mismatch")
    results = {
        "training_risk_sets": model.training_counts,
        "fit_seconds": fit_seconds,
        "validation_full_predict_ms": first_ms,
        "batch_1024_median_ms": float(np.median(samples)),
        "validation": {},
        "monotonicity_violations_before": int(
            ((old[:, 0] > old[:, 1]) | (old[:, 1] > old[:, 2])).sum()
        ),
        "monotonicity_violations_after": int(
            (
                (coherent[:, 0] > coherent[:, 1]) | (coherent[:, 1] > coherent[:, 2])
            ).sum()
        ),
    }
    for j, (_, right) in enumerate(INTERVALS):
        y = pd.to_numeric(
            validation[f"service_within_{right}"], errors="coerce"
        ).to_numpy(float, na_value=np.nan)
        mask, labels = risk_set(validation, *INTERVALS[j])
        results["validation"][str(right)] = {
            "coherent": metrics(validation, y, coherent[:, j]),
            "independent": metrics(validation, y, old[:, j]),
            "conditional_risk_set": {"n": int(mask.sum()), "events": int(labels.sum())},
        }
    path = output / "survival.joblib"
    joblib.dump(model, path, compress=3)
    restored = joblib.load(path)
    if not np.array_equal(restored.predict(validation), coherent):
        raise AssertionError("survival artifact reload mismatch")
    results["artifact_reload_equal"] = True
    results["artifact_sha256"] = file_hash(path)
    write_json(output / "results.json", results)
    write_json(
        output / "digest.json",
        {
            "sha256": digest(
                {
                    k: v
                    for k, v in results.items()
                    if k
                    not in (
                        "fit_seconds",
                        "validation_full_predict_ms",
                        "batch_1024_median_ms",
                        "artifact_sha256",
                    )
                }
            )
        },
    )
    print(
        json.dumps(
            {
                "risk_sets": model.training_counts,
                "fit_seconds": fit_seconds,
                "violations_before": results["monotonicity_violations_before"],
                "violations_after": results["monotonicity_violations_after"],
                "brier": {
                    k: {
                        m: v[m]["customer_weighted"]["brier"]
                        for m in ("coherent", "independent")
                    }
                    for k, v in results["validation"].items()
                },
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
