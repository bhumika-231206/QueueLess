"""Explicitly gated Phase 3D evaluation; development loaders remain protected."""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from queueless.analysis.access import identity
from queueless.analysis.contracts import DATASET, ROOT
from queueless.data.manifests import file_hash
from queueless.data.serialization import digest, read_json, write_json
from queueless.data.splits import read_splits
from queueless.evaluation.comparison import paired, probability_report, report
from queueless.evaluation.targets import construct
from queueless.ml.access import permitted_observations
from queueless.ml.features import RAW
from queueless.ml.pipelines import probability as positive_probability

CONFIG = ROOT / "configs/evaluation/phase3d_v1.json"
CONFIG_SHA256 = "8486aced37f4eb2ce18497f32871e29f3b8b0b8951d4493b1a1e1c5ae1547ff9"
ARTIFACTS = {
    "baselines": "phase3b_v1_verified/models/baselines.joblib",
    "forest": "phase3b_v1_verified/models/forest.joblib",
    "xgboost": "phase3b_v1_verified/models/xgboost.joblib",
    "workload_residual": "phase3c_stage12_v1/workload_residual.joblib",
    "queue_state_residual": "phase3c_stage12_v1/queue_state_residual.joblib",
    "interval_point_and_bounds": "phase3c_stage3_v1/interval.joblib",
    "independent_5": "phase3b_v1_verified/models/service_within_5.joblib",
    "independent_15": "phase3b_v1_verified/models/service_within_15.joblib",
    "independent_30": "phase3b_v1_verified/models/service_within_30.joblib",
    "coherent": "phase3c_stage4_v1/survival.joblib",
}


def frozen_config(path: Path = CONFIG) -> dict:
    if file_hash(path) != CONFIG_SHA256:
        raise ValueError("frozen Phase 3D protocol hash mismatch")
    cfg = read_json(path)
    if (
        cfg["version"] != "phase3d-v1"
        or cfg["preselected_point_candidate"] != "xgboost"
    ):
        raise ValueError("unfrozen final protocol")
    if cfg["bootstrap"] != {
        "replicates": 2000,
        "seed": 2026121502,
        "unit": "whole_run",
        "strata": "scenario_configuration",
        "interval": "percentile_95",
    }:
        raise ValueError("bootstrap protocol changed")
    return cfg


def verify_identities(
    cfg: dict, directory: Path = DATASET, artifacts: Path | None = None
) -> dict:
    """Hash bytes only; no protected observation decoding."""
    artifacts = artifacts or ROOT / "artifacts/ml"
    manifest = identity(directory)
    if manifest["logical_digest"] != cfg["dataset_logical_digest"]:
        raise ValueError("dataset logical digest mismatch")
    for name, expected in cfg["dataset_file_sha256"].items():
        if file_hash(directory / name) != expected:
            raise ValueError(f"dataset file changed: {name}")
    for name, expected in cfg["candidate_artifact_sha256"].items():
        if file_hash(artifacts / ARTIFACTS[name]) != expected:
            raise ValueError(f"candidate artifact changed: {name}")
    return manifest


def protected_frame(
    partition: str,
    *,
    authorized: bool,
    cfg: dict,
    directory: Path = DATASET,
    artifacts: Path | None = None,
) -> pd.DataFrame:
    if not authorized or partition not in ("id_test", "ood_test"):
        raise ValueError(
            "final-test authorization and one protected partition required"
        )
    manifest = verify_identities(cfg, directory, artifacts)
    splits = read_splits(directory / "splits.csv")
    allowed = {r["run_id"] for r in splits if r["partition"] == partition}
    expected = cfg["partitions"][partition]
    if len(allowed) != expected["runs"]:
        raise ValueError("protected run count mismatch")
    metadata = {
        r["metadata"]["run_id"]: r["metadata"]
        for r in manifest["runs"]
        if r["metadata"]["run_id"] in allowed
    }
    rows = []
    for obs in permitted_observations(directory / "observations.parquet", allowed):
        meta = metadata[obs.run_id]
        start = pd.Timestamp(meta["simulated_start_time"])
        end = pd.Timestamp(meta["simulated_end_time"])
        rows.append(
            {
                "run_id": obs.run_id,
                "scenario_id": obs.scenario_id,
                "observation_id": obs.observation_id,
                "minute_of_day": obs.arrival_time.hour * 60
                + obs.arrival_time.minute
                + obs.arrival_time.second / 60,
                "potential_followup": (end - obs.arrival_time).total_seconds() / 60,
                "run_duration_minutes": (end - start).total_seconds() / 60,
                "wait": obs.waiting_time_minutes,
                "service": obs.service_duration_minutes,
                "censor_duration": obs.waiting_lower_bound_minutes,
                "status": obs.outcome_status.value,
                "queue": obs.queue_length_at_arrival,
                "active": obs.active_counters,
                "busy": obs.busy_counters_at_arrival,
            }
        )
    frame = pd.DataFrame(rows).replace({None: np.nan})
    if (
        len(frame) != expected["observations"]
        or frame.observation_id.duplicated().any()
    ):
        raise ValueError("protected observation count or IDs mismatch")
    return construct(frame)


def relative_degradation(
    reference: float | None, current: float | None
) -> float | None:
    if (
        reference is None
        or current is None
        or not np.isfinite(reference)
        or not np.isfinite(current)
        or reference <= 0
    ):
        return None
    return float((current - reference) / reference)


def regime_masks(frame: pd.DataFrame, cfg: dict, rates: dict) -> dict:
    cap = frame.active
    rho = rates["lambda"] / (rates["mu"] * cap.where(cap > 0))
    return {
        "queue_0": frame.queue == 0,
        "queue_1_to_2": frame.queue.between(1, 2),
        "queue_3_plus": frame.queue >= 3,
        "capacity_0": cap == 0,
        "capacity_1": cap == 1,
        "capacity_2_plus": cap >= 2,
        "capacity_missing": cap.isna(),
        "load_low": rho < 0.5,
        "load_moderate": (rho >= 0.5) & (rho < 0.9),
        "load_near_capacity": (rho >= 0.9) & (rho < 1),
        "load_unstable": rho >= 1,
        **{
            f"scenario_{family}": frame.scenario_id.str.startswith(family + "-")
            for family in cfg["slices"]["scenario_families"]
        },
    }


def regime_reports(
    frame: pd.DataFrame, cfg: dict, predictions: dict, rates: dict
) -> dict:
    result = {}
    eligible = np.isfinite(frame.y15.to_numpy(float))
    for name, values in regime_masks(frame, cfg, rates).items():
        mask = np.asarray(values, bool)
        count = int((mask & eligible).sum())
        runs = int(frame.loc[mask & eligible, "run_id"].nunique())
        supported = (
            count >= cfg["slice_minimum"]["scoreable_customers"]
            and runs >= cfg["slice_minimum"]["independent_runs"]
        )
        result[name] = {
            "scoreable": count,
            "runs": runs,
            "supported": supported,
            "metrics": {
                model: report(
                    frame.loc[mask].reset_index(drop=True), "y15", pred[mask]
                )["customer_weighted"]
                for model, pred in predictions.items()
            }
            if supported
            else None,
        }
    return result


def summarize(frame: pd.DataFrame, cfg: dict, models: dict) -> dict:
    """Pure scoring on an explicitly provided frame; usable with controlled fixtures."""
    X = frame.loc[:, RAW]
    baselines, _ = models["baselines"].predict(frame)
    predictions = dict(baselines)
    clipping = {}
    for name in ("forest", "xgboost"):
        raw = models[name].predict(X)
        predictions[name] = np.clip(raw, 0, 15)
        clipping[name] = float(np.mean(raw != predictions[name]))
    for name in ("workload_residual", "queue_state_residual"):
        predictions[name], clipping[name] = models[name].predict_parts(frame)
    bounds = models["interval_point_and_bounds"].predict(frame)
    predictions["interval_point"] = np.clip(
        models["interval_point_and_bounds"].point_model.predict(X), 0, 15
    )
    interval_raw = models["interval_point_and_bounds"].point_model.predict(X)
    clipping["interval_point"] = float(
        np.mean(interval_raw != predictions["interval_point"])
    )
    point = {name: report(frame, "y15", values) for name, values in predictions.items()}
    large_error = {
        name: int(
            (
                np.isfinite(frame.y15.to_numpy(float))
                & np.isfinite(values)
                & (
                    np.abs(values - frame.y15.to_numpy(float))
                    > cfg["large_absolute_error_minutes"]
                )
            ).sum()
        )
        for name, values in predictions.items()
    }
    raw_coverage = {
        name: float(np.isfinite(values).mean()) for name, values in predictions.items()
    }
    pair_names = [cfg["primary_pair"], *cfg["secondary_pairs"]]
    comparisons = {
        f"{a}_minus_{b}": paired(
            frame,
            frame.y15,
            predictions[a],
            predictions[b],
            cfg["bootstrap"]["seed"],
            cfg["bootstrap"]["replicates"],
        )
        for a, b in pair_names
    }
    common_coverage = {
        name: {
            "scoreable_target": int(np.isfinite(frame.y15.to_numpy(float)).sum()),
            "common_customers": value["customers"],
            "fraction_of_scoreable": value["customers"]
            / int(np.isfinite(frame.y15.to_numpy(float)).sum())
            if np.isfinite(frame.y15.to_numpy(float)).any()
            else None,
        }
        for name, value in comparisons.items()
    }
    primary = comparisons["xgboost_minus_queue_state"]["customer_weighted"]
    clear = bool(primary and primary["ci95"][1] < -cfg["practical_improvement_minutes"])
    eligible = np.isfinite(frame.y15.to_numpy(float))
    widths = bounds[:, 1] - bounds[:, 0]
    covered = (frame.y15.to_numpy(float) >= bounds[:, 0]) & (
        frame.y15.to_numpy(float) <= bounds[:, 1]
    )
    interval = {
        "coverage": float(covered[eligible].mean()) if eligible.any() else None,
        "mean_width": float(widths[eligible].mean()) if eligible.any() else None,
        "scoreable": int(eligible.sum()),
    }
    by_run = []
    for _, indices in frame.groupby("run_id", sort=True).indices.items():
        held = indices[eligible[indices]]
        if len(held):
            by_run.append((float(covered[held].mean()), float(widths[held].mean())))
    interval["equal_run_coverage"] = (
        float(np.mean([v[0] for v in by_run])) if by_run else None
    )
    interval["equal_run_width"] = (
        float(np.mean([v[1] for v in by_run])) if by_run else None
    )
    interval["regimes"] = {
        name: {
            "scoreable": int((eligible & np.asarray(mask)).sum()),
            "coverage": float(covered[eligible & np.asarray(mask)].mean())
            if (eligible & np.asarray(mask)).any()
            else None,
            "mean_width": float(widths[eligible & np.asarray(mask)].mean())
            if (eligible & np.asarray(mask)).any()
            else None,
        }
        for name, mask in regime_masks(frame, cfg, models["baselines"].rates).items()
    }
    coherent = models["coherent"].predict(frame)
    independent = np.column_stack(
        [positive_probability(models[f"independent_{h}"], X) for h in (5, 15, 30)]
    )
    probability = {}
    for j, h in enumerate((5, 15, 30)):
        y = pd.to_numeric(frame[f"service_within_{h}"], errors="coerce").to_numpy(
            float, na_value=np.nan
        )
        probability[str(h)] = {
            "coherent": probability_report(y, coherent[:, j]),
            "independent": probability_report(y, independent[:, j]),
            "scoreable": int(np.isfinite(y).sum()),
            "excluded": int((~np.isfinite(y)).sum()),
            "equal_run_brier": {
                label: float(
                    np.mean(
                        [
                            np.mean(
                                (
                                    pred[indices][np.isfinite(y[indices])]
                                    - y[indices][np.isfinite(y[indices])]
                                )
                                ** 2
                            )
                            for _, indices in frame.groupby(
                                "run_id", sort=True
                            ).indices.items()
                            if np.isfinite(y[indices]).any()
                        ]
                    )
                )
                if np.isfinite(y).any()
                else None
                for label, pred in (
                    ("coherent", coherent[:, j]),
                    ("independent", independent[:, j]),
                )
            },
        }
    return {
        "point": point,
        "large_error_counts": large_error,
        "raw_prediction_coverage": raw_coverage,
        "regimes": regime_reports(frame, cfg, predictions, models["baselines"].rates),
        "clipping": clipping,
        "comparisons": comparisons,
        "common_cohort_coverage": common_coverage,
        "primary_clear_practical_improvement": clear,
        "interval": interval,
        "probability": probability,
        "ordering_violations": {
            "independent": int(
                (
                    (independent[:, 0] > independent[:, 1])
                    | (independent[:, 1] > independent[:, 2])
                ).sum()
            ),
            "coherent": int(
                (
                    (coherent[:, 0] > coherent[:, 1])
                    | (coherent[:, 1] > coherent[:, 2])
                ).sum()
            ),
        },
    }


def evaluate(
    partition: str, *, authorized: bool, output: Path, cfg_path: Path = CONFIG
) -> dict:
    if not authorized:
        raise ValueError("explicit final-test execution authorization required")
    cfg = frozen_config(cfg_path)
    if output.exists():
        raise ValueError("refuse to overwrite final evaluation")
    frame = protected_frame(partition, authorized=authorized, cfg=cfg)
    models = {
        name: joblib.load(ROOT / "artifacts/ml" / path)
        for name, path in ARTIFACTS.items()
    }
    result = summarize(frame, cfg, models)
    output.mkdir(parents=True)
    receipt = {
        "partition": partition,
        "protocol_sha256": file_hash(cfg_path),
        "dataset_digest": cfg["dataset_logical_digest"],
        "candidate_hashes": cfg["candidate_artifact_sha256"],
        "results": result,
    }
    write_json(output / "results.json", receipt)
    write_json(output / "digest.json", {"sha256": digest(receipt)})
    return receipt


def compare_receipts(id_path: Path, ood_path: Path, cfg_path: Path = CONFIG) -> dict:
    """Compare frozen result receipts without reopening either outcome partition."""
    frozen_config(cfg_path)
    id_result, ood_result = read_json(id_path), read_json(ood_path)
    if id_result["partition"] != "id_test" or ood_result["partition"] != "ood_test":
        raise ValueError("ID and OOD receipts required in order")
    expected = file_hash(cfg_path)
    if any(r["protocol_sha256"] != expected for r in (id_result, ood_result)):
        raise ValueError("result protocol identity mismatch")
    return {
        name: {
            "id_mae": id_result["results"]["point"][name]["customer_weighted"]["mae"],
            "ood_mae": ood_result["results"]["point"][name]["customer_weighted"]["mae"],
            "relative_degradation": relative_degradation(
                id_result["results"]["point"][name]["customer_weighted"]["mae"],
                ood_result["results"]["point"][name]["customer_weighted"]["mae"],
            ),
        }
        for name in frozen_config(cfg_path)["point_candidates"]
    }
