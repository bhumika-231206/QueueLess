"""Fit baselines on training only and evaluate only allowed partitions."""

import hashlib
import time

import numpy as np
import pandas as pd

from queueless.analysis.access import load
from queueless.analysis.contracts import ROOT, Scope
from queueless.data.serialization import read_json
from queueless.evaluation.baselines import (
    GlobalBaseline,
    GroupBaseline,
    mmc,
    service_probability,
    workload,
)
from queueless.evaluation.features import build
from queueless.evaluation.metrics import binary, paired_run_bootstrap, regression
from queueless.evaluation.targets import construct

CONFIG_PATH = ROOT / "configs/evaluation/phase3a_v1.json"
CONFIG = read_json(CONFIG_PATH)


def _prediction_sets(train, current, horizon):
    mean = GlobalBaseline("mean").fit(train)
    median = GlobalBaseline("median").fit(train)
    minimum = CONFIG["minimum_group_customers"]
    tod = GroupBaseline(("time_bin",), minimum=minimum).fit(train)
    queue = GroupBaseline(("queue",), minimum=minimum).fit(train)
    outputs = {
        "global_mean": mean.predict(current),
        "global_median": median.predict(current),
    }
    tod_values, tod_reasons = tod.predict(current, mean.value)
    queue_values, queue_reasons = queue.predict(current, mean.value)
    outputs["time_of_day"] = tod_values
    outputs["time_of_day_native"] = np.where(
        [reason is None for reason in tod_reasons], tod_values, np.nan
    )
    outputs["queue_state"] = queue_values
    outputs["queue_state_native"] = np.where(
        [reason is None for reason in queue_reasons],
        queue_values,
        np.nan,
    )

    service = pd.to_numeric(train.service, errors="coerce").dropna()
    rate_mu = 1 / float(service.mean()) if len(service) and service.mean() > 0 else None
    run_exposure = train.groupby("run_id").run_duration_minutes.first().sum()
    rate_lambda = len(train) / run_exposure if run_exposure > 0 else None
    work = []
    analytical = []
    single_server = []
    p15 = []
    unsupported = {}
    for row in current.itertuples():
        estimate = workload(row.queue, row.busy, row.active, rate_mu, horizon)
        work.append(estimate.value if estimate.available else np.nan)
        if not estimate.available:
            reason = f"workload:{estimate.reason}"
            unsupported[reason] = unsupported.get(reason, 0) + 1
        estimate = mmc(rate_lambda, rate_mu, row.active, horizon)
        analytical.append(estimate.value if estimate.available else np.nan)
        if not estimate.available:
            reason = f"mmc:{estimate.reason}"
            unsupported[reason] = unsupported.get(reason, 0) + 1
        estimate = mmc(rate_lambda, rate_mu, 1, horizon)
        single_server.append(estimate.value if estimate.available else np.nan)
        if not estimate.available:
            reason = f"mm1:{estimate.reason}"
            unsupported[reason] = unsupported.get(reason, 0) + 1
        prob = service_probability(rate_lambda, rate_mu, row.active, horizon)
        p15.append(prob.value if prob.available else np.nan)
    outputs["workload_clipped_point"] = np.asarray(work)
    outputs["mmc_restricted"] = np.asarray(analytical)
    outputs["mm1_restricted"] = np.asarray(single_server)
    return (
        outputs,
        np.asarray(p15),
        unsupported,
        {
            "arrival_rate_per_minute": rate_lambda,
            "service_rate_per_minute": rate_mu,
            "parameter_fit": "training partition only; pooled across runs",
        },
    )


def _run_weighted(actual, predicted, runs):
    frame = pd.DataFrame({"actual": actual, "predicted": predicted, "run": runs})
    per_run = []
    for _, group in frame.groupby("run"):
        result = regression(group.actual, group.predicted)
        if result["mae"] is not None:
            per_run.append(result)
    if not per_run:
        return {"n_runs": 0, "mae": None, "rmse": None, "bias": None}
    return {
        "n_runs": len(per_run),
        **{
            key: float(np.mean([row[key] for row in per_run]))
            for key in ("mae", "rmse", "bias")
        },
    }


def _regimes(frame, actual, predictions, rates):
    operational = frame.active > 0
    rho = pd.Series(np.nan, index=frame.index, dtype=float)
    if rates["arrival_rate_per_minute"] and rates["service_rate_per_minute"]:
        rho.loc[operational] = rates["arrival_rate_per_minute"] / (
            rates["service_rate_per_minute"] * frame.loc[operational, "active"]
        )
    regimes = {
        "queue_empty": frame.queue == 0,
        "queue_short_1_to_2": frame.queue.between(1, 2),
        "queue_long_3_plus": frame.queue >= 3,
        "estimated_load_low_rho_lt_0_5": rho < 0.5,
        "estimated_load_moderate_rho_0_5_to_0_9": (rho >= 0.5) & (rho < 0.9),
        "estimated_load_near_capacity_rho_0_9_to_1": (rho >= 0.9) & (rho < 1),
        "estimated_load_unstable_rho_ge_1": rho >= 1,
        "no_operational_counters": frame.active == 0,
    }
    result = {}
    for name, mask in regimes.items():
        result[name] = {
            model: regression(np.asarray(actual)[mask], pred[mask])
            for model, pred in predictions.items()
        }
    return result


def evaluate(partition="validation", purpose="Phase 3A frozen protocol"):
    if partition not in ("train", "validation"):
        raise ValueError("protected partition")
    started = time.perf_counter()
    train_data = load(Scope("train"))
    train = construct(train_data.frame)
    current = (
        train.copy()
        if partition == "train"
        else construct(load(Scope("validation", purpose)).frame)
    )
    horizon = CONFIG["primary_horizon_minutes"]
    width = CONFIG["group_bins"]["time_of_day_minutes"]
    train["time_bin"] = (train.minute_of_day // width).astype(int)
    current["time_bin"] = (current.minute_of_day // width).astype(int)
    feature_frame = build(current)
    predictions, prob15, unsupported, fitted_rates = _prediction_sets(
        train, current, horizon
    )
    target = current.y15.to_numpy(dtype=float)
    reports = {}
    for name, pred in predictions.items():
        reports[name] = {
            "native_coverage": float(np.isfinite(pred).mean()),
            "restricted_15": regression(target, pred),
            "run_weighted": _run_weighted(target, pred, current.run_id),
        }
    eligible = np.isfinite(target)
    reports["mmc_service_within_15"] = binary(
        current.loc[eligible, "service_within_15"], prob15[eligible]
    )
    comparisons = {}
    for left, right in (
        ("global_mean", "mmc_restricted"),
        ("time_of_day", "queue_state"),
    ):
        common = (
            eligible & np.isfinite(predictions[left]) & np.isfinite(predictions[right])
        )
        comparisons[f"{left}_minus_{right}"] = {
            "common_cohort_n": int(common.sum()),
            "common_cohort_runs": int(current.loc[common, "run_id"].nunique()),
            "scenario_composition": {
                str(key): int(value)
                for key, value in current.loc[common, "scenario_id"]
                .value_counts()
                .sort_index()
                .items()
            },
            "paired_run_bootstrap": paired_run_bootstrap(
                target[common],
                predictions[left][common],
                predictions[right][common],
                current.loc[common, "run_id"],
                current.loc[common, "scenario_id"],
                seed=CONFIG["bootstrap_seed"],
                replicates=CONFIG["bootstrap_replicates"],
            ),
        }
    return {
        "partition": partition,
        "evaluation_mode": "training_fit_resubstitution"
        if partition == "train"
        else "held_out_validation",
        "rows": len(current),
        "dataset_digest": train_data.logical_digest,
        "evaluation_config_sha256": hashlib.sha256(
            CONFIG_PATH.read_bytes()
        ).hexdigest(),
        "features": list(feature_frame.columns),
        "historical_features_supported": False,
        "target_counts": {
            f"eligible_y{h}": int(current[f"y{h}_eligible"].sum()) for h in (5, 15, 30)
        }
        | {"exact_wait": int(current.wait.notna().sum())},
        "scheduled_followup_counts": {
            f"followup_y{h}": int(current[f"y{h}_followup_eligible"].sum())
            for h in (5, 15, 30)
        },
        "training_fitted_rates": fitted_rates,
        "unsupported_prediction_counts": unsupported,
        "comparisons": comparisons,
        "baselines": reports,
        "regimes": _regimes(current, target, predictions, fitted_rates),
        "runtime_seconds": time.perf_counter() - started,
    }
