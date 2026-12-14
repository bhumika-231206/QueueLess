"""Behavioral safeguards for fold-safe hybrid residual learning."""

import numpy as np
import pandas as pd
import pytest

from queueless.ml.artifacts import predict_artifact, save_verified
from queueless.ml.hybrid import ResidualHybrid, SelectedBaseline


def frame():
    rows = []
    for run in range(8):
        for queue in range(4):
            rows.append(
                {
                    "run_id": f"r{run}",
                    "scenario_id": "s",
                    "queue": queue,
                    "active": 2,
                    "busy": 1,
                    "minute_of_day": 600 + run,
                    "y15": float(queue + run % 2),
                    "service": 3.0,
                }
            )
    return pd.DataFrame(rows)


def candidate():
    return {
        "family": "xgboost",
        "params": {"n_estimators": 5, "max_depth": 2, "learning_rate": 0.1},
    }


def test_unsupported_baseline_and_capacity():
    with pytest.raises(ValueError, match="unsupported"):
        ResidualHybrid("mmc", candidate(), 3)
    data = frame()
    data.loc[0, "active"] = 0
    data.loc[0, "busy"] = 0
    values = SelectedBaseline("workload").fit(data).predict(data)
    assert np.isnan(values[0])


def test_reconstruction_and_row_alignment():
    data = frame()
    model = ResidualHybrid("workload", candidate(), 3).fit(data)
    shuffled = data.iloc[::-1].copy()
    result, fraction = model.predict_parts(shuffled)
    raw = model.baseline.predict(shuffled) + model.residual_model.predict(
        shuffled.loc[:, ("queue", "active", "busy", "minute_of_day")]
    )
    np.testing.assert_allclose(result, np.clip(raw, 0, 15), equal_nan=True)
    assert 0 <= fraction <= 1
    assert len(result) == len(shuffled)


def test_outer_held_out_outcomes_do_not_affect_fit():
    data = frame()
    training, held = data.iloc[:-4], data.iloc[-4:]
    first = ResidualHybrid("queue_state", candidate(), 3).fit(training)
    changed = held.copy()
    changed["y15"] = 1000
    np.testing.assert_array_equal(first.predict(held), first.predict(changed))


def test_residual_training_excludes_held_out_fold():
    data = frame()
    first = ResidualHybrid("queue_state", candidate(), 3).fit(data)
    changed = data.copy()
    changed.loc[changed.run_id == "r7", "y15"] = 15
    second = ResidualHybrid("queue_state", candidate(), 3).fit(changed)
    # Changing labels affects the fitted model but never prediction-time inputs.
    assert not np.array_equal(first.predict(data), second.predict(data))


def test_inner_baseline_fit_never_sees_its_held_runs(monkeypatch):
    data = frame()
    original_fit = SelectedBaseline.fit
    original_predict = SelectedBaseline.predict
    fit_runs = []
    comparisons = []

    def fit_spy(self, subset):
        fit_runs.append(set(subset.run_id))
        return original_fit(self, subset)

    def predict_spy(self, subset):
        comparisons.append((fit_runs[-1], set(subset.run_id)))
        return original_predict(self, subset)

    monkeypatch.setattr(SelectedBaseline, "fit", fit_spy)
    monkeypatch.setattr(SelectedBaseline, "predict", predict_spy)
    ResidualHybrid("queue_state", candidate(), 3).fit(data)
    assert len(comparisons) == 4
    assert all(not training & held for training, held in comparisons)


def test_hybrid_artifact_exact_reload(tmp_path):
    data = frame()
    model = ResidualHybrid("workload", candidate(), 3).fit(data)
    path = tmp_path / "hybrid.joblib"
    receipt = save_verified(model, data, path, {"kind": "test"})
    assert receipt["reload_equal"]
    np.testing.assert_array_equal(
        predict_artifact(path, data, trusted_local=True), model.predict(data)
    )
    with pytest.raises(ValueError, match="trusted"):
        predict_artifact(path, data)
