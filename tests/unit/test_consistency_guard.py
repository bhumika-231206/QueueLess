"""Serving guard tests; frozen research predictions remain unchanged."""

from datetime import UTC, datetime

import numpy as np
import pytest
from fastapi.testclient import TestClient

from queueless.api.app import create_app
from queueless.ml.serving import FrozenModels, load_frozen_models
from queueless.services.consistency import TOLERANCE_MINUTES, assess


def test_feasible_infeasible_bounds_and_tolerance():
    probabilities = (0.5, 0.8, 0.9)
    # Bounds: 5*(.5)+10*(.2)=4.5; 5+10*(.5)=10.
    for value in (4.5, 6.0, 10.0, 4.5 - TOLERANCE_MINUTES / 2):
        assert assess(value, probabilities).status == "compatible"
    for value in (4.5 - TOLERANCE_MINUTES * 2, 10 + TOLERANCE_MINUTES * 2):
        assert assess(value, probabilities).status == "incompatible"


@pytest.mark.parametrize(
    ("values", "reason"),
    [
        (None, "probability_output_unavailable"),
        ((-0.1, 0.2, 0.3), "invalid_probability_output"),
        ((0.2, 1.1, 1.1), "invalid_probability_output"),
        ((float("nan"), 0.3, 0.4), "invalid_probability_output"),
        ((0.4, 0.3, 0.5), "nonmonotonic_probability_output"),
        ((0.3, 0.5, 0.4), "nonmonotonic_probability_output"),
    ],
)
def test_invalid_probabilities_are_unavailable(values, reason):
    result = assess(6, values)
    assert result.status == "unavailable"
    assert result.reason == reason


@pytest.mark.frozen_artifacts
def test_synthetic_demo_single_batch_and_separate_model():
    models = load_frozen_models()
    payload = {
        "arrival_time": datetime(2026, 1, 15, 12, 3, tzinfo=UTC).isoformat(),
        "queue_length_at_arrival": 4,
        "active_counters": 3,
        "busy_counters_at_arrival": 3,
    }
    with TestClient(create_app(model_loader=lambda: models)) as client:
        single = client.post("/api/v1/predictions/current", json=payload)
        batch = client.post(
            "/api/v1/predictions/current/batch", json={"items": [payload, payload]}
        )
    assert single.status_code == batch.status_code == 200
    row = single.json()
    assert batch.json()["items"] == [row, row]
    assert row["service_probabilities"] is None
    assert row["probability_availability"] == {
        "status": "withheld",
        "reason": "standalone_point_incompatible",
    }
    assert row["standalone_probability_consistency"]["status"] == "incompatible"
    assert row["interval_probability_consistency"]["status"] == "incompatible"
    assert row["standalone_xgboost"]["restricted_wait_minutes_15"] == pytest.approx(
        6.548007488250732
    )
    assert row["interval"]["point_restricted_wait_minutes_15"] == pytest.approx(
        4.867127418518066
    )
    assert (
        row["interval"]["artifact_sha256"]
        != row["standalone_xgboost"]["artifact_sha256"]
    )


@pytest.mark.frozen_artifacts
def test_missing_and_bad_probability_outputs_do_not_replace_points():
    models = load_frozen_models()

    class SurvivalStub:
        def __init__(self, values):
            self.values = values

        def predict(self, _raw):
            return self.values

    payload = {
        "arrival_time": "2026-12-14T12:00:00Z",
        "queue_length_at_arrival": 2,
        "active_counters": 3,
        "busy_counters_at_arrival": 2,
    }
    for values, reason in (
        (None, "probability_output_unavailable"),
        (np.asarray([[0.6, 0.5, 0.7]]), "nonmonotonic_probability_output"),
    ):
        stub = FrozenModels(models.point, models.interval, SurvivalStub(values))
        with TestClient(create_app(model_loader=lambda stub=stub: stub)) as client:
            body = client.post("/api/v1/predictions/current", json=payload).json()
        assert body["standalone_xgboost"]["restricted_wait_minutes_15"] > 0
        assert body["service_probabilities"] is None
        assert body["probability_availability"]["reason"] == reason
