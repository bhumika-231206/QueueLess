"""Focused split-interval invariants."""

import numpy as np
import pandas as pd
import pytest

from queueless.ml.intervals import RestrictedInterval, conformal_radius
from queueless.ml.splits import subset_runs


def test_finite_sample_rank_and_bounds():
    assert conformal_radius([0, 1, 2, 3, 4], [0, 0, 0, 0, 0], 0.8) == 4
    assert conformal_radius([0, 1, 2, 3], [0, 0, 0, 0], 0.9) == 3


def test_invalid_or_censored_calibration_rejected():
    with pytest.raises(ValueError):
        conformal_radius([1, np.nan], [1, 2], 0.9)
    with pytest.raises(ValueError):
        conformal_radius([16], [1], 0.9)


def test_whole_run_stratified_split_is_deterministic():
    frame = pd.DataFrame(
        [(f"{s}{r}", s) for s in ("a", "b") for r in range(10)],
        columns=["run_id", "scenario_id"],
    )
    first = subset_runs(frame, 0.2, 42)
    assert first == subset_runs(frame, 0.2, 42)
    assert len(first) == 4
    assert sum(r.startswith("a") for r in first) == 2
    assert sum(r.startswith("b") for r in first) == 2


def test_bounded_intervals_and_reordered_rows():
    class Point:
        def predict(self, x):
            return x.queue.to_numpy(float)

    frame = pd.DataFrame(
        {
            "queue": [14, 0, 8],
            "active": [2] * 3,
            "busy": [1] * 3,
            "minute_of_day": [1] * 3,
        }
    )
    model = RestrictedInterval(Point(), 3)
    np.testing.assert_array_equal(model.predict(frame), [[11, 15], [0, 3], [5, 11]])
    np.testing.assert_array_equal(
        model.predict(frame.iloc[::-1]), [[5, 11], [0, 3], [11, 15]]
    )
