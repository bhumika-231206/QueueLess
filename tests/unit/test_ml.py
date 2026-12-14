"""Standalone ML contract tests without research outcomes."""

from dataclasses import replace

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from queueless.data.parquet_io import observation_schema
from queueless.evaluation.comparison import paired, probability_report, report, score
from queueless.ml.access import load, permitted_observations
from queueless.ml.artifacts import predict_artifact, save_verified
from queueless.ml.contracts import bounded, config, numerical_digest
from queueless.ml.diagnostics import perturb
from queueless.ml.features import ArrivalTransformer, raw_features
from queueless.ml.pipelines import pipeline, probability, probability_pipeline
from queueless.ml.splits import assign_folds, subset_runs
from queueless.ml.training import select_candidate


def frame():
    return pd.DataFrame(
        {
            "queue": [0, 1, 2, 4, 8, 3, 1, 0] * 5,
            "active": [2] * 40,
            "busy": [1, 2, 2, 2, 2, 2, 2, 0] * 5,
            "minute_of_day": np.arange(40) * 5,
            "run_id": [f"r{i // 4}" for i in range(40)],
            "scenario_id": ["a"] * 20 + ["b"] * 20,
        }
    )


def test_features_exclude_outcomes_provenance_and_future():
    data = frame()
    changed = data.assign(
        wait=1e9,
        status="completed",
        scenario_id="forbidden",
        potential_followup=0,
        simulator_truth=1e9,
    )
    pd.testing.assert_frame_equal(
        ArrivalTransformer().transform(data), ArrivalTransformer().transform(changed)
    )
    assert set(raw_features(data)) == {"queue", "active", "busy", "minute_of_day"}


def test_missing_and_zero_capacity_are_distinct():
    data = frame().iloc[:3].copy()
    data.loc[0, ["active", "busy"]] = [0, 0]
    data.loc[1, ["active", "busy"]] = np.nan
    x = ArrivalTransformer().transform(data)
    assert np.isnan(x.loc[0, "queue_per_active"])
    assert x.loc[0, "zero_capacity"] == 1
    assert x.loc[1, "active_missing"] == 1 and x.loc[1, "zero_capacity"] == 0
    assert x.loc[2, "idle"] == 0
    with pytest.raises(ValueError):
        raw_features(data.assign(busy=3))


@pytest.mark.parametrize("ablation", ["queue", "counters", "time", "ratios"])
def test_ablation_removes_dependencies(ablation):
    transformed = ArrivalTransformer(ablation).transform(frame())
    if ablation in ("queue", "counters", "ratios"):
        assert "queue_per_active" not in transformed
    if ablation == "time":
        assert "time_sin" not in transformed


def test_folds_are_reproducible_and_whole_runs():
    data = frame()
    first = assign_folds(data, 123)
    assert first == assign_folds(data.sample(frac=1, random_state=1), 123)
    assert len(first) == 10
    for fold in range(5):
        assert sum(v == fold for v in first.values()) == 2
        fit = set(data.loc[data.run_id.map(first) != fold, "run_id"])
        held = set(data.loc[data.run_id.map(first) == fold, "run_id"])
        assert not fit & held
    assert subset_runs(data, 0.5, 12) == subset_runs(data, 0.5, 12)


def test_preprocessing_statistics_only_use_fit_rows():
    data = frame()
    data.loc[0, "queue"] = np.nan
    model = pipeline({"family": "ridge", "params": {"alpha": 1}}, 7)
    model.fit(data.iloc[:20], np.arange(20))
    before = model.named_steps["impute"].statistics_.copy()
    held = data.iloc[20:].copy()
    held["queue"] = 1e8
    model.predict(held)
    np.testing.assert_array_equal(before, model.named_steps["impute"].statistics_)
    assert before[0] == np.nanmedian(data.iloc[:20].queue)


@pytest.mark.parametrize(
    "family,params",
    [
        ("linear", {}),
        ("ridge", {"alpha": 1}),
        ("forest", {"n_estimators": 5, "max_depth": 3}),
        ("xgboost", {"n_estimators": 5, "max_depth": 2}),
    ],
)
def test_deterministic_training_and_reload(tmp_path, family, params):
    x = frame()
    y = np.minimum(x.queue * 2, 15).to_numpy()
    candidate = {"family": family, "params": params}
    a = pipeline(candidate, 12).fit(x, y)
    b = pipeline(candidate, 12).fit(x, y)
    if family == "forest":
        assert a.named_steps["model"].n_jobs == 1
    np.testing.assert_array_equal(a.predict(x), b.predict(x))
    path = tmp_path / f"{family}.joblib"
    assert save_verified(a, x, path, {}, 15)["reload_equal"]
    np.testing.assert_array_equal(
        predict_artifact(path, x, trusted_local=True), bounded(a.predict(x), 15)[0]
    )
    with pytest.raises(ValueError, match="trusted"):
        predict_artifact(path, x)


@pytest.mark.parametrize("label", [0, 1])
def test_constant_class_probabilities(label):
    x = frame()
    model = probability_pipeline(np.full(len(x), label), 2).fit(
        x, np.full(len(x), label)
    )
    np.testing.assert_array_equal(probability(model, x), np.full(len(x), label))
    assert (
        probability_report(np.full(len(x), label), probability(model, x))["brier"] == 0
    )


def test_all_missing_imputation_and_bounds():
    x = frame()
    x[["queue", "active", "busy", "minute_of_day"]] = np.nan
    model = pipeline({"family": "ridge", "params": {"alpha": 1}}, 2).fit(
        x, np.arange(len(x)) % 15
    )
    assert np.isfinite(model.predict(x)).all()
    p, f = bounded([-1, 5, 20], 15)
    assert p.tolist() == [0, 5, 15] and f == pytest.approx(2 / 3)


def test_bootstrap_weights_common_cohort_and_replay():
    data = pd.DataFrame({"run_id": ["a", "b", "b", "b"], "scenario_id": ["s"] * 4})
    result = paired(data, [0] * 4, [1, 3, 3, 3], [0] * 4, replicates=2000)
    assert result["customer_weighted"]["mae_difference"] == 2.5
    assert result["equal_run"]["mae_difference"] == 2
    assert result == paired(data, [0] * 4, [1, 3, 3, 3], [0] * 4, replicates=2000)
    supported = paired(data, [0] * 4, [1, 3, 3, 3], [np.nan, 0, 0, 0])
    assert supported["customers"] == 3
    assert score([1, 2], [np.nan, np.nan])["n"] == 0
    assert score([1, 2], [np.nan, np.nan])["prediction_coverage"] == 0


def test_equal_run_metrics_and_empty_regimes():
    data = frame().assign(y15=0)
    result = report(data, "y15", np.ones(len(data)))
    assert result["equal_run_mean_metrics"]["p90_absolute_error"] == 1
    assert result["regimes"]["zero_capacity"]["n"] == 0


def test_permutation_preserves_counter_state_and_recomputes_ratios():
    data = frame()
    data["active"] = np.where(data.index % 2, 2, 3)
    shuffled = perturb(data, "queue_and_capacity", np.random.default_rng(3))
    assert (shuffled.busy <= shuffled.active).all()
    x = ArrivalTransformer().transform(shuffled)
    np.testing.assert_allclose(x.queue_per_active, shuffled.queue / shuffled.active)


@pytest.mark.parametrize("partition", ["id_test", "ood_test", "all", "train,id_test"])
def test_protected_request_rejected_before_file_access(partition, tmp_path):
    with pytest.raises(ValueError, match="protected"):
        load(partition, directory=tmp_path / "absent")


def test_parquet_filters_before_domain_decode(tmp_path, observation, monkeypatch):
    from dataclasses import asdict

    import queueless.ml.access as access

    allowed = replace(observation, run_id="allowed")
    forbidden = replace(observation, run_id="protected", observation_id="protected")
    rows = [asdict(allowed), asdict(forbidden)]
    # Deliberately corrupt protected outcome ordering; it must never reach domain validation.
    rows[1]["service_end_time"] = rows[1]["arrival_time"]
    path = tmp_path / "data.parquet"
    pq.write_table(pa.Table.from_pylist(rows, schema=observation_schema()), path)
    original = access.decode
    decoded = []

    def spy(kind, value, *args):
        decoded.append(value["run_id"])
        return original(kind, value, *args)

    monkeypatch.setattr(access, "decode", spy)
    result = list(permitted_observations(path, {"allowed"}))
    assert len(result) == 1 and decoded == ["allowed"]


def test_frozen_config_and_selection_and_digest():
    cfg = config()
    assert len(cfg["candidates"]) == 15
    assert (
        select_candidate(
            {"queue_state": 0.66, "forest": 0.63}, ["queue_state", "forest"], 0.05
        )
        == "queue_state"
    )
    assert numerical_digest(
        {"metrics": [1], "artifacts": {"hash": "a"}}
    ) == numerical_digest({"metrics": [1], "artifacts": {"hash": "b"}})
