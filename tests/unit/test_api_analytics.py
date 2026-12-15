"""Focused Phase 4D analytics and operator boundary checks."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from queueless.api.app import create_app
from queueless.api.settings import Settings
from queueless.domain.enums import SourceType
from queueless.domain.operational import OperationalLocation, QueueSnapshot
from queueless.services.analytics import summarize_snapshots
from queueless.storage.sqlite import SQLiteOperationalRepository

TOKEN = "operator-test-secret-12345678901234567890"
START = datetime(2026, 1, 1, tzinfo=UTC)


def _snapshot(
    minute: int, queue: int | None, operational: int | None, busy: int | None
) -> QueueSnapshot:
    return QueueSnapshot(
        observation_id=str(uuid4()),
        location_id="demo",
        measured_at=START + timedelta(minutes=minute),
        ingested_at=START + timedelta(hours=2),
        queue_length=queue,
        operational_counters=operational,
        busy_counters=busy,
        source_type=SourceType.SYNTHETIC,
        provenance_ref=str(uuid4()),
        measurement_method="synthetic_demo",
    )


def _client(
    tmp_path, *, token: str | None = TOKEN, rate: int = 600, body: int = 1_048_576
):
    repo = SQLiteOperationalRepository(tmp_path / "api.sqlite3")
    repo.initialize()
    repo.add_location(
        OperationalLocation(
            location_id="demo",
            display_name="Fictional demo",
            timezone_label="UTC",
            configured_counters=3,
            is_active=True,
            created_at=START,
            location_kind="synthetic_demo",
        )
    )
    for row in (
        _snapshot(0, 4, 2, 1),
        _snapshot(15, None, None, None),
        _snapshot(30, 8, 2, 2),
    ):
        repo.add_snapshot(row)
    return TestClient(
        create_app(
            Settings(
                load_models=False,
                database_path=repo.path,
                operator_token=token,
                rate_limit_per_minute=rate,
                max_body_bytes=body,
            )
        )
    )


def test_analytics_observation_weighting_empty_buckets_and_boundaries(tmp_path):
    with _client(tmp_path) as client:
        response = client.get(
            "/api/v1/locations/demo/analytics",
            params={
                "start": START.isoformat(),
                "end": (START + timedelta(hours=1)).isoformat(),
                "bucket_minutes": 15,
            },
            headers={"Authorization": f"Bearer {TOKEN}"},
        )
    assert response.status_code == 200
    data = response.json()
    assert data["source_type"] == "synthetic"
    assert data["measurement_count"] == 3
    assert data["queue_length"] == {"mean": 6.0, "median": 6.0, "maximum": 8}
    assert data["missing_measurement_counts"] == {
        "queue_length": 1,
        "operational_counters": 1,
        "busy_counters": 1,
    }
    assert data["mean_counter_utilization"] == 0.75
    assert [row["measurement_count"] for row in data["buckets"]] == [1, 1, 1, 0]
    assert data["buckets"][3]["queue_length"]["mean"] is None
    assert data["peak_periods"][0]["queue_length"]["maximum"] == 8
    assert data["time_weighted_queue_length"] is None
    assert data["actual_wait_minutes"] is None


def test_analytics_is_operator_only_and_bounded(tmp_path):
    with _client(tmp_path) as client:
        url = "/api/v1/locations/demo/analytics"
        params = {
            "start": START.isoformat(),
            "end": (START + timedelta(hours=1)).isoformat(),
        }
        assert client.get(url, params=params).status_code == 401
        assert (
            client.get(
                url, params=params, headers={"Authorization": "Bearer wrong"}
            ).status_code
            == 401
        )
        headers = {"Authorization": f"Bearer {TOKEN}"}
        assert (
            client.get(
                url,
                params={**params, "end": (START + timedelta(days=32)).isoformat()},
                headers=headers,
            ).status_code
            == 422
        )
        assert (
            client.get(
                url, params={**params, "bucket_minutes": 7}, headers=headers
            ).status_code
            == 422
        )
    with _client(tmp_path / "disabled", token=None) as client:
        assert client.get(url, params=params).status_code == 403


def test_analytics_empty_window_is_undefined():
    result = summarize_snapshots([], START, START + timedelta(minutes=30), 15)
    assert result["measurement_count"] == 0
    assert result["queue_length"]["mean"] is None
    assert result["mean_counter_utilization"] is None
    assert result["occupied_bucket_count"] == 0


def test_request_body_rate_and_openapi_controls(tmp_path):
    with _client(tmp_path, rate=1, body=1024) as client:
        assert client.get("/api/v1/locations").status_code == 200
        response = client.get("/api/v1/locations")
        assert response.status_code == 429
        assert response.json()["code"] == "rate_limited"
        assert client.get("/api/v1/health").status_code == 200
    with _client(tmp_path / "body", body=1024) as client:
        response = client.post(
            "/api/v1/observations",
            content=b"x" * 1025,
            headers={"Authorization": f"Bearer {TOKEN}"},
        )
        assert response.status_code == 413
        assert response.json()["code"] == "body_too_large"
    app = create_app(Settings(load_models=False, openapi_enabled=False))
    with TestClient(app) as client:
        assert client.get("/openapi.json").status_code == 404


def test_secret_not_in_settings_repr_or_error(tmp_path):
    settings = Settings(
        load_models=False, operator_token=TOKEN, database_path=tmp_path / "missing.db"
    )
    assert TOKEN not in repr(settings)
    with TestClient(create_app(settings)) as client:
        response = client.get(
            "/api/v1/locations/demo/analytics",
            params={
                "start": START.isoformat(),
                "end": (START + timedelta(hours=1)).isoformat(),
            },
            headers={"Authorization": "Bearer wrong"},
        )
        assert TOKEN not in response.text


def test_database_unavailable_and_synthetic_real_separation(tmp_path):
    with _client(tmp_path) as client:
        repo = client.app.state.repository
        repo.path.unlink()
        response = client.get(
            "/api/v1/locations/demo/analytics",
            params={
                "start": START.isoformat(),
                "end": (START + timedelta(hours=1)).isoformat(),
            },
            headers={"Authorization": f"Bearer {TOKEN}"},
        )
        assert response.status_code == 503
        assert response.json()["code"] == "database_unavailable"


def test_real_location_analytics_cannot_include_demo_measurements(tmp_path):
    repo = SQLiteOperationalRepository(tmp_path / "sources.sqlite3")
    repo.initialize()
    for location_id, kind in (("demo", "synthetic_demo"), ("real_site", "operational")):
        repo.add_location(
            OperationalLocation(
                location_id=location_id,
                display_name=location_id,
                timezone_label="UTC",
                configured_counters=3,
                is_active=True,
                created_at=START,
                location_kind=kind,
            )
        )
    repo.add_snapshot(_snapshot(0, 9, 3, 2))
    repo.add_snapshot(
        QueueSnapshot(
            observation_id=str(uuid4()),
            location_id="real_site",
            measured_at=START,
            ingested_at=START + timedelta(minutes=1),
            queue_length=1,
            operational_counters=2,
            busy_counters=1,
            source_type=SourceType.REAL,
            provenance_ref=str(uuid4()),
            measurement_method="manual_count",
        )
    )
    with TestClient(
        create_app(
            Settings(load_models=False, database_path=repo.path, operator_token=TOKEN)
        )
    ) as client:
        result = client.get(
            "/api/v1/locations/real_site/analytics",
            params={
                "start": START.isoformat(),
                "end": (START + timedelta(hours=1)).isoformat(),
            },
            headers={"Authorization": f"Bearer {TOKEN}"},
        )
        assert result.status_code == 200
        assert result.json()["source_type"] == "real"
        assert result.json()["queue_length"]["mean"] == 1
        assert result.json()["measurement_count"] == 1


@pytest.mark.frozen_artifacts
def test_complete_synthetic_demo_workflow(tmp_path):
    repo = SQLiteOperationalRepository(tmp_path / "workflow.sqlite3")
    repo.initialize()
    repo.add_location(
        OperationalLocation(
            location_id="demo",
            display_name="Fictional demo",
            timezone_label="UTC",
            configured_counters=3,
            is_active=True,
            created_at=START,
            location_kind="synthetic_demo",
        )
    )
    repo.add_snapshot(_snapshot(0, 4, 3, 2))
    with TestClient(
        create_app(Settings(database_path=repo.path, operator_token=TOKEN))
    ) as client:
        assert client.get("/api/v1/ready").status_code == 200
        assert (
            client.get("/api/v1/locations/demo").json()["location_kind"]
            == "synthetic_demo"
        )
        assert (
            client.get("/api/v1/locations/demo/queue-status").json()["freshness_status"]
            == "synthetic_demo"
        )
        prediction = client.post(
            "/api/v1/predictions/current",
            json={
                "arrival_time": START.isoformat(),
                "queue_length_at_arrival": 4,
                "active_counters": 3,
                "busy_counters_at_arrival": 2,
            },
        )
        assert prediction.status_code == 200
        assert (
            0
            <= prediction.json()["standalone_xgboost"]["restricted_wait_minutes_15"]
            <= 15
        )
        analytics = client.get(
            "/api/v1/locations/demo/analytics",
            params={
                "start": START.isoformat(),
                "end": (START + timedelta(hours=1)).isoformat(),
            },
            headers={"Authorization": f"Bearer {TOKEN}"},
        )
        assert analytics.status_code == 200
        assert analytics.json()["source_type"] == "synthetic"
        assert analytics.json()["queue_length"]["mean"] == 4
