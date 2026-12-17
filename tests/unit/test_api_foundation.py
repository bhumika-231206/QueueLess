"""Phase 4A transport behavior without model or database integrations."""

import time
from datetime import UTC, datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from queueless.api.app import _database_current, _database_signature, create_app
from queueless.api.contracts import PredictionRequest
from queueless.api.settings import Settings
from queueless.storage.sqlite import SQLiteOperationalRepository


def _prediction(**changes):
    data = {
        "arrival_time": "2026-12-14T12:00:00Z",
        "queue_length_at_arrival": None,
        "active_counters": 2,
        "busy_counters_at_arrival": None,
    }
    return data | changes


def test_factory_health_readiness_and_openapi():
    with TestClient(create_app(Settings(load_models=False))) as client:
        assert client.get("/api/v1/health").json() == {"status": "alive"}
        ready = client.get("/api/v1/ready")
        assert ready.status_code == 503
        assert ready.json()["code"] == "not_ready"
        assert ready.json()["request_id"] == ready.headers["x-request-id"]
        schema = client.get("/openapi.json").json()
        assert "/api/v1/health" in schema["paths"]
        assert "/api/v1/predictions/current" in schema["paths"]
        assert client.get("/docs").status_code == 200


def test_readiness_cache_expires_and_detects_database_changes(tmp_path):
    database = tmp_path / "ready.sqlite3"
    repository = SQLiteOperationalRepository(database)
    repository.initialize()
    with TestClient(
        create_app(Settings(database_path=database, load_models=False))
    ) as client:
        app = client.app
        assert _database_current(app)
        app.state.database_checked_at = time.monotonic() - 4
        assert not _database_current(app)
        app.state.database_checked_at = time.monotonic()
        database.write_bytes(b"corrupt")
        assert _database_signature(database) != app.state.database_signature
        assert not _database_current(app)
        response = client.get("/api/v1/ready")
        assert response.status_code == 503
        assert response.json()["details"]["database_available"] is False


def test_readiness_recovers_after_database_creation(tmp_path):
    database = tmp_path / "late.sqlite3"
    with TestClient(
        create_app(Settings(database_path=database, load_models=False))
    ) as client:
        assert client.app.state.database_available is False
        SQLiteOperationalRepository(database).initialize()
        response = client.get("/api/v1/ready")
        assert response.status_code == 503  # Models are intentionally unavailable.
        assert response.json()["details"]["database_available"] is True


def test_periodic_readiness_probe_detects_database_failure(tmp_path, monkeypatch):
    database = tmp_path / "failure.sqlite3"
    SQLiteOperationalRepository(database).initialize()
    with TestClient(
        create_app(Settings(database_path=database, load_models=False))
    ) as client:
        assert client.app.state.database_available is True
        monkeypatch.setattr(SQLiteOperationalRepository, "is_ready", lambda self: False)
        deadline = time.monotonic() + 3
        while time.monotonic() < deadline:
            response = client.get("/api/v1/ready")
            if response.json()["details"]["database_available"] is False:
                break
            time.sleep(0.05)
        else:
            pytest.fail("periodic database failure was not detected")


@pytest.mark.parametrize(
    "change",
    [
        {"arrival_time": "2026-12-14T12:00:00"},
        {"arrival_time": "2026-12-14T12:00:00+05:30"},
        {"queue_length_at_arrival": -1},
        {"active_counters": -1},
        {"busy_counters_at_arrival": 3},
        {"active_counters": None, "busy_counters_at_arrival": 0},
        {"unexpected": "x"},
    ],
)
def test_prediction_rejects_invalid_input(change):
    with TestClient(create_app(Settings(load_models=False))) as client:
        response = client.post(
            "/api/v1/predictions/current", json=_prediction(**change)
        )
        assert response.status_code == 422
        assert response.json()["code"] == "validation_error"
        assert "input" not in response.text


def test_missingness_and_zero_capacity_are_distinct():
    missing = PredictionRequest.model_validate(_prediction(active_counters=None))
    zero = PredictionRequest.model_validate(
        _prediction(active_counters=0, busy_counters_at_arrival=0)
    )
    assert missing.active_counters is None
    assert zero.active_counters == 0
    assert zero.busy_counters_at_arrival == 0
    assert missing.arrival_time == datetime(2026, 12, 14, 12, tzinfo=UTC)
    with pytest.raises(ValidationError):
        PredictionRequest.model_validate(
            _prediction(
                arrival_time=datetime.now(UTC).astimezone(timezone(timedelta(hours=5)))
            )
        )


def test_no_prediction_is_invented_and_batch_limit():
    with TestClient(
        create_app(Settings(max_batch_size=1, load_models=False))
    ) as client:
        assert (
            client.post("/api/v1/predictions/current", json=_prediction()).status_code
            == 503
        )
        one = client.post(
            "/api/v1/predictions/current/batch", json={"items": [_prediction()]}
        )
        assert one.status_code == 503
        two = client.post(
            "/api/v1/predictions/current/batch",
            json={"items": [_prediction(), _prediction()]},
        )
        assert two.status_code == 413
        assert two.json()["code"] == "batch_too_large"


def test_request_ids_cors_and_errors(caplog):
    settings = Settings(cors_origins=("http://localhost:3000",), load_models=False)
    with TestClient(create_app(settings)) as client:
        request_id = "9a0cd572-2d71-4aec-b0a2-73d16c438fb1"
        valid = client.get("/api/v1/health", headers={"X-Request-ID": request_id})
        assert valid.headers["x-request-id"] == request_id
        invalid = client.get("/missing", headers={"X-Request-ID": "bad id / secret"})
        assert invalid.status_code == 404
        assert invalid.json()["request_id"] == invalid.headers["x-request-id"]
        assert invalid.headers["x-request-id"] != "bad id / secret"
        allowed = client.options(
            "/api/v1/health",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "GET",
            },
        )
        assert allowed.headers["access-control-allow-origin"] == "http://localhost:3000"
        denied = client.options(
            "/api/v1/health",
            headers={
                "Origin": "https://unknown.example",
                "Access-Control-Request-Method": "GET",
            },
        )
        assert "access-control-allow-origin" not in denied.headers
    logged = caplog.text
    assert '"event": "request"' in logged
    assert "bad id / secret" not in logged


def test_settings_environment_and_validation(monkeypatch):
    monkeypatch.setenv("QUEUELESS_API_MAX_BATCH_SIZE", "7")
    monkeypatch.setenv("QUEUELESS_API_CORS_ORIGINS", "http://localhost:3000")
    monkeypatch.setenv("QUEUELESS_API_FRESHNESS_SECONDS", "60")
    assert Settings.from_env().max_batch_size == 7
    assert Settings.from_env().freshness_seconds == 60
    with pytest.raises(ValueError):
        Settings(cors_origins=("*",))
    with pytest.raises(ValueError):
        Settings(max_batch_size=0)
    with pytest.raises(ValueError):
        Settings(freshness_seconds=0)
    with pytest.raises(ValueError):
        Settings(operator_token="short")
    assert "hidden-token" not in repr(
        Settings(operator_token="hidden-token-123456789012345678901234")
    )
    monkeypatch.setenv("QUEUELESS_API_MAX_BATCH_SIZE", "invalid")
    with pytest.raises(ValueError):
        Settings.from_env()
