from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from queueless.analysis.aggregation import run_table
from queueless.analysis.contracts import Scope, protocol
from queueless.analysis.descriptive import availability, summarize
from queueless.analysis.features import ARRIVAL_FIELDS, audit
from queueless.analysis.inference import bootstrap_mean, contrast, stratified_run_mean
from queueless.analysis.queueing import comparable_burst, offered_load
from queueless.analysis.survival import km, restricted
from queueless.domain import ContractError
from queueless.simulation import make_scenario


@pytest.mark.parametrize(
    "partition", ["id_test", "ood_test", "all", "train,id_test", ""]
)
def test_protected_scope(partition):
    with pytest.raises(ContractError):
        Scope(partition)


def test_validation_explicit_scope():
    assert Scope().partition == "train"
    with pytest.raises(ContractError):
        Scope("validation")
    assert Scope("validation", "frozen protocol check").partition == "validation"
    assert protocol()["bootstrap_replicates"] == 2000


def test_descriptive_defined_quantiles():
    x = summarize([0, 1, 2, 3, np.nan])
    assert x["median"] == 1.5 and x["iqr"] == 1.5
    assert x["sd"] == pytest.approx(np.sqrt(5 / 3))
    assert x["missing"] == 1 and x["p99"] is None
    assert x["zero_fraction"] == 0.25


def test_empty_constant_and_small():
    assert summarize([])["mean"] is None
    assert summarize([2])["sd"] is None
    assert summarize([0] * 100)["p99"] == 0
    assert summarize([2] * 100)["skewness"] is None


def fixture_frame():
    rows = []
    for r in range(12):
        for w in (1.0, 3.0, np.nan):
            rows.append(
                dict(
                    run_id=str(r),
                    scenario_id="fixture-A",
                    family="fixture",
                    variant="A",
                    wait=w,
                    service=np.nan,
                    censor_duration=20 if np.isnan(w) else np.nan,
                    status="waiting" if np.isnan(w) else "in_service",
                    potential_followup=20.0,
                    queue=1,
                    active=2,
                    busy=1,
                )
            )
    return pd.DataFrame(rows)


def test_status_and_censoring():
    a = availability(fixture_frame())
    assert a["counts"]["known_waits"] == 24
    assert a["counts"]["in_service"] == 24
    assert a["counts"]["waiting"] == 12


def test_restricted_potential_followup_not_completion():
    f = fixture_frame()
    result = restricted(f, 15, 123)
    assert result["eligible"] == 36
    assert result["customer_weighted"] == pytest.approx(19 / 3)
    assert restricted(f, 30, 123)["eligible"] == 0
    f.loc[0, "potential_followup"] = 1
    assert restricted(f, 15, 123)["eligible"] == 35


def test_restricted_rejects_inconsistent_censor_bound():
    f = fixture_frame()
    f.loc[f.status == "waiting", "censor_duration"] = 5
    with pytest.raises(ValueError):
        restricted(f, 15, 123)


def test_survival_known_and_unreached_median():
    f = fixture_frame()
    r = km(f, 123)
    assert r["median_minutes"] == 3
    assert r["survival"][0] == 1
    assert max(r["grid_minutes"]) <= 20
    f["wait"] = np.nan
    f["censor_duration"] = 20
    f["status"] = "waiting"
    r = km(f, 123)
    assert r["median_minutes"] is None and all(x == 1 for x in r["survival"])
    assert all(x is None for x in r["ci95_lower"])


def test_survival_abandoned_unknown_not_censored():
    f = fixture_frame()
    f.loc[f.wait.isna(), "status"] = "abandoned"
    assert not km(f, 123)["supported"]  # 24 known rows below protocol minimum


def test_survival_all_immediate_service():
    f = fixture_frame()
    f["wait"] = 0.0
    f["status"] = "in_service"
    result = km(f, 123)
    assert result["grid_minutes"] == [0.0]
    assert result["survival"] == [0.0]
    assert result["median_minutes"] == 0.0


def test_run_unit_differs_from_customer_weight():
    f = fixture_frame()
    f.loc[f.run_id == "0", "wait"] = 30
    runs = run_table(f)
    assert len(runs) == 12
    assert runs.loc[runs.run_id == "0", "mean_wait"].iloc[0] == 30
    assert bootstrap_mean([1] * 10, seed=123)["ci95"] == [1, 1]
    assert bootstrap_mean([1] * 9, seed=123)["ci95"] is None


def test_whole_run_bootstrap_replay_and_strata():
    runs = run_table(fixture_frame())
    a = stratified_run_mean(runs, "mean_wait", 123)
    assert a == stratified_run_mean(runs, "mean_wait", 123)
    assert a["ci95"] == [2, 2]
    assert contrast([2] * 12, [1] * 12, 123)["ci95"] == [1, 1]


def test_zero_capacity_and_allowlist():
    assert np.isinf(offered_load(1, 0))
    assert np.isnan(offered_load(0, 0))
    assert offered_load(1, 2) == 0.5
    assert set(audit()["arrival_fields"]) == ARRIVAL_FIELDS
    assert "wait" not in ARRIVAL_FIELDS and "rho" not in ARRIVAL_FIELDS


def test_configuration_contrast_gate():
    from queueless.domain import ScenarioKind

    normal = make_scenario(ScenarioKind.NORMAL_WEEKDAY)
    burst = make_scenario(ScenarioKind.ARRIVAL_BURST)
    assert comparable_burst(normal, burst)
    assert not comparable_burst(normal, replace(burst, warmup_seconds=10))
