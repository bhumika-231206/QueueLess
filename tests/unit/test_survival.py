"""Focused interval-risk and coherent-probability tests."""

import numpy as np
import pandas as pd
import pytest

from queueless.ml.survival import DiscreteSurvival, risk_set


def observations():
    return pd.DataFrame(
        {
            "status": [
                "completed",
                "completed",
                "completed",
                "waiting",
                "waiting",
                "abandoned",
                "unknown",
            ],
            "wait": [0, 5, 10, np.nan, np.nan, np.nan, np.nan],
            "censor_duration": [np.nan, np.nan, np.nan, 30, 7, 20, np.nan],
            "potential_followup": [30] * 7,
            "queue": [0, 1, 2, 3, 4, 5, 6],
            "active": [2] * 7,
            "busy": [1] * 7,
            "minute_of_day": [600] * 7,
        }
    )


def test_risk_sets_immediate_boundaries_and_censoring():
    x = observations()
    mask, labels = risk_set(x, 0, 5)
    assert np.flatnonzero(mask).tolist() == [0, 1, 2, 3, 4]
    assert labels.tolist() == [1, 1, 0, 0, 0]
    mask, labels = risk_set(x, 5, 15)
    assert np.flatnonzero(mask).tolist() == [2, 3]
    assert labels.tolist() == [1, 0]
    mask, labels = risk_set(x, 15, 30)
    assert np.flatnonzero(mask).tolist() == [3]
    assert labels.tolist() == [0]


def test_insufficient_followup_is_never_negative():
    x = observations()
    x.loc[3, "censor_duration"] = 14
    x.loc[4, "potential_followup"] = 4
    mask, labels = risk_set(x, 5, 15)
    assert np.flatnonzero(mask).tolist() == [2]
    assert labels.tolist() == [1]
    with pytest.raises(ValueError):
        risk_set(x, 1, 5)


def test_cumulative_hazards_are_bounded_monotone_and_reload(tmp_path):
    import joblib

    x = observations().iloc[:5].copy()
    x.loc[4, "wait"] = 20
    x.loc[4, "status"] = "completed"
    model = DiscreteSurvival(3).fit(x)
    p = model.predict(x)
    assert p.shape == (5, 3)
    assert ((p >= 0) & (p <= 1)).all()
    assert (np.diff(p, axis=1) >= -1e-15).all()
    path = tmp_path / "survival.joblib"
    joblib.dump(model, path)
    np.testing.assert_array_equal(joblib.load(path).predict(x), p)
