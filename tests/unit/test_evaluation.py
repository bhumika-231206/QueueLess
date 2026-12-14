import numpy as np
import pandas as pd
import pytest

from queueless.analysis.contracts import Scope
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


def _outcomes():
    return pd.DataFrame(
        {
            "potential_followup": [60, 60, 60, 60, 10, 60],
            "status": [
                "completed",
                "waiting",
                "abandoned",
                "unknown",
                "waiting",
                "in_service",
            ],
            "wait": [7.0, np.nan, np.nan, np.nan, np.nan, 20.0],
            "censor_duration": [np.nan, 20.0, np.nan, np.nan, 9.0, np.nan],
        }
    )


def test_restricted_targets_distinguish_exact_censored_abandoned_and_unknown():
    result = construct(_outcomes())
    assert result.loc[0, "y15"] == 7
    assert result.loc[1, "y15"] == 15
    assert result.loc[2:4, "y15"].isna().all()
    assert result.loc[2, "y15_followup_eligible"]
    assert result.loc[3, "y15_followup_eligible"]
    assert not result.loc[4, "y15_followup_eligible"]
    assert result.loc[0, "service_within_5"] == 0
    assert result.loc[1, "service_within_15"] == 0
    assert pd.isna(result.loc[2, "service_within_15"])


def test_followup_eligibility_does_not_depend_on_observed_wait_outcome():
    rows = _outcomes().iloc[[0, 1]].copy()
    rows.loc[0, "wait"] = np.nan
    rows.loc[0, "status"] = "waiting"
    rows.loc[0, "censor_duration"] = 20
    result = construct(rows)
    assert result.y15_eligible.tolist() == [True, True]


def test_prediction_features_ignore_outcomes_and_future_columns():
    frame = pd.DataFrame(
        {
            "run_id": ["r", "r"],
            "arrival_minutes": [0, 2],
            "minute_of_day": [720, 722],
            "queue": [1, 2],
            "active": [2, 2],
            "busy": [1, 2],
            "wait": [1, 999],
            "simulator_truth": [1e9, -1],
        }
    )
    features = build(frame)
    assert {"queue", "active", "busy", "minute_of_day_sin"} <= set(features.columns)
    assert not {"wait", "simulator_truth"} & set(features.columns)
    assert features.iloc[0].past_arrivals_30m != features.iloc[
        1
    ].past_arrivals_30m or np.isnan(features.iloc[0].past_arrivals_30m)


def test_global_and_group_baselines_fit_training_and_fallback():
    train = pd.DataFrame({"y15": [1.0, 3.0], "bin": [0, 1]})
    mean = GlobalBaseline().fit(train)
    groups = GroupBaseline(("bin",), minimum=2).fit(train)
    values, reasons = groups.predict(pd.DataFrame({"bin": [0]}), mean.value)
    assert mean.value == 2
    assert values.tolist() == [2]
    assert reasons == ["cold_start_or_sparse_group"]


def test_mmc_reference_restricted_probability_and_single_server_equivalence():
    # M/M/1, lambda=1/10 and mu=1/5: rho=.5, Wq=5 minutes.
    m1 = mmc(0.1, 0.2, 1)
    assert m1.available and m1.value == pytest.approx(5)
    mc1 = mmc(0.1, 0.2, 1, horizon=15)
    assert mc1.value == pytest.approx(0.5 * (1 - np.exp(-1.5)) / 0.1)
    probability = service_probability(0.1, 0.2, 1, 15)
    assert probability.value == pytest.approx(1 - 0.5 * np.exp(-1.5))
    assert mmc(0.1, 0.2, 1).value == pytest.approx(m1.value)


def test_erlang_c_two_server_reference_and_probability_monotonicity():
    # For lambda=.1, mu=.2, c=2, Erlang-C p(wait)=.1 and r=.3.
    estimate = mmc(0.1, 0.2, 2)
    assert estimate.value == pytest.approx(1 / 3)
    restricted = mmc(0.1, 0.2, 2, horizon=15)
    assert restricted.value == pytest.approx(0.1 * (1 - np.exp(-4.5)) / 0.3)
    early = service_probability(0.1, 0.2, 2, 5).value
    later = service_probability(0.1, 0.2, 2, 15).value
    assert 0 <= early <= later <= 1


def test_mmc_handles_zero_capacity_missing_unstable_and_near_critical():
    assert mmc(1, 1, 0).reason == "zero_operational_counters"
    assert not mmc(None, 1, 2).available
    assert not mmc(2, 1, 2).available
    estimate = mmc(0.999999, 1, 1, horizon=15)
    assert estimate.available and 0 <= estimate.value <= 15


def test_workload_does_not_treat_unknown_busy_as_zero():
    assert workload(2, None, 3, 0.2).reason == "busy_count_unknown"
    assert workload(2, 1, 3, 0.2, 15).kind == "clipped_point_not_restricted_expectation"


def test_metrics_and_paired_run_bootstrap_are_correct_and_reproducible():
    report = regression([1, 2, np.nan], [2, 4, 0])
    assert report["mae"] == 1.5
    assert report["bias"] == 1.5
    args = (
        [1, 2, 3, 4],
        [2, 3, 4, 5],
        [1, 2, 3, 4],
        ["a", "a", "b", "b"],
        ["x", "x", "y", "y"],
    )
    one = paired_run_bootstrap(*args, seed=7, replicates=200)
    two = paired_run_bootstrap(*args, seed=7, replicates=200)
    assert one == two
    assert one["n_runs"] == 2
    assert binary([0, 1, pd.NA], [0.2, 0.8, 0.5])["brier"] == pytest.approx(0.04)


def test_protected_partition_scope_is_rejected():
    with pytest.raises(ValueError, match="protected"):
        Scope("ood_test")
