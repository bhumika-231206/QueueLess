"""Read-only validation diagnostic for independently trained frozen predictors.

This command never loads protected ID/OOD partitions or fits a model. It emits
aggregate counts only; no observation identifiers or outcomes are reported.
"""

import json
from datetime import UTC, datetime

import numpy as np
import pandas as pd
from fastapi.testclient import TestClient

from queueless.api.app import create_app
from queueless.ml.access import load
from queueless.ml.features import RAW
from queueless.ml.pipelines import probability
from queueless.ml.serving import load_frozen_models


def _diagnostic(point: np.ndarray, p5: np.ndarray, p15: np.ndarray) -> dict:
    lower = 5 * (1 - p5) + 10 * (1 - p15)
    upper = 5 + 10 * (1 - p5)
    below = point < lower - 1e-9
    above = point > upper + 1e-9
    return {
        "below_probability_implied_lower_bound": int(below.sum()),
        "above_probability_implied_upper_bound": int(above.sum()),
        "any_violation": int((below | above).sum()),
        "maximum_violation_minutes": float(
            np.maximum(np.maximum(lower - point, point - upper), 0).max()
        ),
    }


def main() -> None:
    models = load_frozen_models()
    state = {
        "arrival_time": "2026-01-15T12:03:00Z",
        "queue_length_at_arrival": 4,
        "active_counters": 3,
        "busy_counters_at_arrival": 3,
    }
    demo = pd.DataFrame([{"queue": 4, "active": 3, "busy": 3, "minute_of_day": 723.0}])
    direct_point, direct_interval, _, direct_probabilities = models.predict(demo)
    hazards = [float(probability(model, demo)[0]) for model in models.survival.models]
    reconstructed = 1 - np.cumprod(1 - np.asarray(hazards))
    with TestClient(create_app(model_loader=lambda: models)) as client:
        response = client.post("/api/v1/predictions/current", json=state)
    if response.status_code != 200:
        raise RuntimeError(f"controlled API inference returned {response.status_code}")
    body = response.json()
    api_point = body["standalone_xgboost"]["restricted_wait_minutes_15"]
    api_interval = body["interval"]["point_restricted_wait_minutes_15"]
    if (
        not np.isclose(api_point, direct_point[0], atol=1e-12)
        or not np.isclose(api_interval, direct_interval[0], atol=1e-12)
        or body["service_probabilities"] is not None
        or body["probability_availability"]["reason"] != "standalone_point_incompatible"
        or not np.allclose(reconstructed, direct_probabilities[0], atol=1e-12)
        or not all(
            1 in model.named_steps["model"].classes_ for model in models.survival.models
        )
    ):
        raise RuntimeError("API, positive-class or hazard reconstruction mismatch")
    transformed = [
        model.named_steps["arrival"].transform(demo)
        for model in (
            models.point,
            models.interval.point_model,
            *models.survival.models,
        )
    ]
    if not all(transformed[0].equals(other) for other in transformed[1:]):
        raise RuntimeError("arrival feature preprocessing differs across models")

    validation = load(
        "validation", purpose="Phase 6A cross-model prediction consistency audit"
    )
    supported = validation[validation.active != 0]
    same_state = (
        (supported.queue == 4) & (supported.active == 3) & (supported.busy == 3)
    )
    near_time = (supported.minute_of_day - 723).abs() <= 15
    raw = supported.loc[:, RAW]
    point, interval_point, _, probabilities = models.predict(raw)
    p5, p15 = probabilities[:, 0], probabilities[:, 1]
    standalone_violation = (point < 5 * (1 - p5) + 10 * (1 - p15) - 1e-9) | (
        point > 5 + 10 * (1 - p5) + 1e-9
    )
    interval_violation = (interval_point < 5 * (1 - p5) + 10 * (1 - p15) - 1e-9) | (
        interval_point > 5 + 10 * (1 - p5) + 1e-9
    )
    result = {
        "protocol": "phase6a-cross-model-diagnostic-v1",
        "partition": "validation_only",
        "validation_arrivals": len(validation),
        "serving_supported_arrivals": len(supported),
        "excluded_zero_capacity": len(validation) - len(supported),
        "demo": {
            "timestamp_utc": datetime(2026, 1, 15, 12, 3, tzinfo=UTC).isoformat(),
            "api_direct_parity": True,
            "positive_class_and_hazard_reconstruction": True,
            "arrival_feature_transform_parity": True,
            "validation_same_counter_queue_state": int(same_state.sum()),
            "validation_same_state_within_15_minute_of_day": int(
                (same_state & near_time).sum()
            ),
            "standalone_y15_minutes": float(direct_point[0]),
            "interval_associated_point_minutes": float(direct_interval[0]),
            "conditional_hazards": hazards,
            "service_probabilities": direct_probabilities[0].tolist(),
            "probability_implied_y15_lower_minutes": float(
                5 * (1 - direct_probabilities[0, 0])
                + 10 * (1 - direct_probabilities[0, 1])
            ),
        },
        "standalone_xgboost": _diagnostic(point, p5, p15),
        "interval_associated_point": _diagnostic(interval_point, p5, p15),
        "joint_violation": int((standalone_violation & interval_violation).sum()),
        "guarded_probability_available": int((~standalone_violation).sum()),
        "guarded_probability_withheld": int(standalone_violation.sum()),
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
