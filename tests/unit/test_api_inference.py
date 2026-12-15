"""Phase 4B inference tests use frozen artifacts and synthetic input only."""

from datetime import UTC, datetime, timedelta, timezone

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from queueless.api.app import create_app
from queueless.api.settings import Settings
from queueless.ml.serving import (
    ARTIFACTS,
    EXPECTED_HASHES,
    ROOT,
    ArtifactUnavailableError,
    load_frozen_models,
    verify_trusted_file,
)
from queueless.services.prediction import ArrivalState, PredictionService


@pytest.fixture(scope="module")
def frozen_models():
    return load_frozen_models()


def _payload(queue=2, active=3, busy=2, second=0):
    return {
        "arrival_time": f"2026-12-14T12:00:{second:02d}Z",
        "queue_length_at_arrival": queue,
        "active_counters": active,
        "busy_counters_at_arrival": busy,
    }


@pytest.mark.parametrize(
    "arrival,queue,active,busy",
    [
        (datetime(2026, 12, 14, 12), 2, 3, 2),
        (datetime(2026, 12, 14, 12, tzinfo=timezone(timedelta(hours=5))), 2, 3, 2),
        (datetime(2026, 12, 14, 12, tzinfo=UTC), -1, 3, 2),
        (datetime(2026, 12, 14, 12, tzinfo=UTC), 2, 1, 2),
        (datetime(2026, 12, 14, 12, tzinfo=UTC), 2, None, 0),
        (datetime(2026, 12, 14, 12, tzinfo=UTC), True, 3, 2),
    ],
)
def test_service_state_validation(arrival, queue, active, busy):
    with pytest.raises(ValueError):
        ArrivalState(arrival, queue, active, busy)


@pytest.mark.frozen_artifacts
def test_verified_startup_once_and_readiness_is_independent(frozen_models, tmp_path):
    calls = []

    def loader():
        calls.append(1)
        return frozen_models

    from queueless.storage.sqlite import SQLiteOperationalRepository

    database_path = tmp_path / "readiness.sqlite3"
    with TestClient(
        create_app(Settings(database_path=database_path), model_loader=loader)
    ) as client:
        assert client.app.state.model_available is True
        assert client.app.state.database_available is False
        readiness = client.get("/api/v1/ready")
        assert readiness.status_code == 503
        assert readiness.json()["details"] == {
            "model_available": True,
            "database_available": False,
        }
        SQLiteOperationalRepository(database_path).initialize()
        assert client.get("/api/v1/ready").status_code == 200
        assert (
            client.post("/api/v1/predictions/current", json=_payload()).status_code
            == 200
        )
        assert (
            client.post("/api/v1/predictions/current", json=_payload()).status_code
            == 200
        )
        assert len(calls) == 1
    assert client.app.state.model_available is False


@pytest.mark.frozen_artifacts
def test_missing_tampered_and_incompatible_artifacts_are_rejected(monkeypatch):
    artifact_root = ROOT / "artifacts/ml"
    with pytest.raises(ArtifactUnavailableError):
        verify_trusted_file(artifact_root, "missing.joblib", "0" * 64)
    with pytest.raises(ArtifactUnavailableError):
        verify_trusted_file(artifact_root, ARTIFACTS["xgboost"], "0" * 64)
    with pytest.raises(ArtifactUnavailableError):
        verify_trusted_file(artifact_root, "../outside.joblib", "0" * 64)

    from queueless.ml import serving

    original = serving._read_metadata

    def incompatible(path):
        value = original(path)
        if path.name == "xgboost.json":
            value["feature_digest"] = "invalid"
        return value

    monkeypatch.setattr(serving, "_read_metadata", incompatible)
    with pytest.raises(ArtifactUnavailableError, match="metadata incompatible"):
        load_frozen_models()


def test_missing_model_returns_controlled_error():
    def missing():
        raise ArtifactUnavailableError("secret/internal/path")

    with TestClient(create_app(model_loader=missing)) as client:
        response = client.post("/api/v1/predictions/current", json=_payload())
        assert response.status_code == 503
        assert response.json()["code"] == "model_unavailable"
        assert "secret/internal/path" not in response.text
        assert client.get("/api/v1/models/metadata").status_code == 503
        assert client.get("/api/v1/ready").status_code == 503
    with TestClient(
        create_app(
            model_loader=lambda: verify_trusted_file(
                ROOT / "artifacts/ml", ARTIFACTS["xgboost"], "0" * 64
            )
        )
    ) as client:
        tampered = client.post("/api/v1/predictions/current", json=_payload())
        assert tampered.status_code == 503
        assert "checksum" not in tampered.text


@pytest.mark.frozen_artifacts
def test_api_matches_direct_frozen_predictions_and_interval_association(frozen_models):
    state = ArrivalState(datetime(2026, 12, 14, 12, tzinfo=UTC), 2, 3, 2)
    direct = PredictionService(frozen_models).predict([state])[0]
    raw = pd.DataFrame([{"queue": 2, "active": 3, "busy": 2, "minute_of_day": 720.0}])
    artifact_point = min(15, max(0, float(frozen_models.point.predict(raw)[0])))
    artifact_interval_point = min(
        15, max(0, float(frozen_models.interval.point_model.predict(raw)[0]))
    )
    artifact_bounds = frozen_models.interval.predict(raw)[0]
    artifact_probabilities = frozen_models.survival.predict(raw)[0]
    with TestClient(create_app(model_loader=lambda: frozen_models)) as client:
        response = client.post("/api/v1/predictions/current", json=_payload())
        assert response.status_code == 200, response.text
        row = response.json()
        assert row["prediction_available"] is True
        assert row["target"] == "restricted_wait_minutes_15"
        assert row["unrestricted_wait_minutes"] is None
        assert (
            row["standalone_xgboost"]["restricted_wait_minutes_15"]
            == direct.point_minutes
        )
        assert direct.point_minutes == artifact_point
        assert direct.interval_point_minutes == artifact_interval_point
        assert direct.lower_minutes == artifact_bounds[0]
        assert direct.upper_minutes == artifact_bounds[1]
        assert direct.probabilities is not None
        assert direct.probabilities[0] == artifact_probabilities[0]
        assert (
            row["interval"]["point_restricted_wait_minutes_15"]
            == direct.interval_point_minutes
        )
        assert row["interval"]["lower_minutes"] == direct.lower_minutes
        assert row["interval"]["upper_minutes"] == direct.upper_minutes
        assert (
            row["interval"]["point_model_id"] != row["standalone_xgboost"]["model_id"]
        )
        assert (
            row["interval"]["artifact_sha256"]
            == EXPECTED_HASHES["interval_point_and_bounds"]
        )
        assert (
            0
            <= row["interval"]["lower_minutes"]
            <= direct.interval_point_minutes
            <= row["interval"]["upper_minutes"]
            <= 15
        )
        probabilities = row["service_probabilities"]
        assert probabilities["service_within_5"] == direct.probabilities[0]
        assert probabilities["service_within_15"] == direct.probabilities[1]
        assert probabilities["service_within_30"] == direct.probabilities[2]
        assert (
            0
            <= direct.probabilities[0]
            <= direct.probabilities[1]
            <= direct.probabilities[2]
            <= 1
        )
        assert row["source_scope"] == "synthetic_research"
        assert row["missing_measurements"] == []


@pytest.mark.frozen_artifacts
def test_batch_order_missingness_bounds_and_validation(frozen_models):
    payloads = [
        _payload(queue=2),
        _payload(queue=None, busy=None, second=1),
        _payload(queue=5, second=2),
    ]
    with TestClient(
        create_app(Settings(max_batch_size=3), model_loader=lambda: frozen_models)
    ) as client:
        response = client.post(
            "/api/v1/predictions/current/batch", json={"items": payloads}
        )
        assert response.status_code == 200, response.text
        rows = response.json()["items"]
        assert len(rows) == len(payloads)
        for payload, row in zip(payloads, rows, strict=True):
            single = client.post("/api/v1/predictions/current", json=payload).json()
            assert row["missing_measurements"] == single["missing_measurements"]
            assert row["standalone_xgboost"][
                "restricted_wait_minutes_15"
            ] == pytest.approx(
                single["standalone_xgboost"]["restricted_wait_minutes_15"], abs=1e-12
            )
            assert row["probability_availability"] == single["probability_availability"]
            if row["service_probabilities"] is not None:
                for key in (
                    "service_within_5",
                    "service_within_15",
                    "service_within_30",
                ):
                    assert row["service_probabilities"][key] == pytest.approx(
                        single["service_probabilities"][key], abs=1e-12
                    )
            else:
                assert single["service_probabilities"] is None
            assert 0 <= row["standalone_xgboost"]["restricted_wait_minutes_15"] <= 15
        assert rows[1]["missing_measurements"] == [
            "queue_length_at_arrival",
            "busy_counters_at_arrival",
        ]
        too_many = client.post(
            "/api/v1/predictions/current/batch",
            json={"items": payloads + [payloads[0]]},
        )
        assert too_many.status_code == 413
        zero = client.post(
            "/api/v1/predictions/current", json=_payload(active=0, busy=0)
        )
        assert zero.status_code == 422
        assert zero.json()["code"] == "unsupported_state"
        invalid = client.post(
            "/api/v1/predictions/current", json=_payload(active=1, busy=2)
        )
        assert invalid.status_code == 422


@pytest.mark.frozen_artifacts
def test_model_metadata_lists_frozen_identities_without_paths(frozen_models):
    with TestClient(create_app(model_loader=lambda: frozen_models)) as client:
        response = client.get("/api/v1/models/metadata")
        assert response.status_code == 200
        metadata = response.json()
        assert metadata["model_available"] is True
        assert metadata["protocol_version"] == "phase3d-v1"
        assert {model["artifact_sha256"] for model in metadata["models"]} == set(
            EXPECTED_HASHES.values()
        )
        assert "artifacts/" not in response.text
        assert "synthetic_research" in response.text
