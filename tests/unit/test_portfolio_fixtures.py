"""Focused checks for locally staged, frozen-model portfolio examples."""

from copy import deepcopy
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from queueless.api.app import create_app
from queueless.api.contracts import PredictionRequest
from queueless.api.settings import Settings
from queueless.domain import ScenarioKind
from queueless.ml.serving import ROOT, load_frozen_models
from tools.generate_portfolio_fixtures import (
    SCHEMA_VERSION,
    STAGING,
    build,
    canonical,
    digest,
    inputs,
    validate_fixture,
)


def test_curated_inputs_are_valid_and_cover_every_family() -> None:
    rows = inputs()
    assert {row["scenario_family"] for row in rows} == {
        kind.value for kind in ScenarioKind
    }
    for row in rows:
        request = PredictionRequest.model_validate(row["request"])
        assert request.arrival_time.utcoffset().total_seconds() == 0
        assert request.active_counters > 0
        assert row["input_kind"] == "curated_fictional_arrival_state"
        assert row["simulation_seed"] is None
        assert set(row["request"]) == {
            "arrival_time",
            "queue_length_at_arrival",
            "active_counters",
            "busy_counters_at_arrival",
        }


@pytest.mark.frozen_artifacts
def test_staged_fixture_replays_exactly_and_preserves_guard() -> None:
    fixture, receipt = build(ROOT)
    validate_fixture(fixture)
    assert fixture["schema_version"] == SCHEMA_VERSION
    assert (STAGING / "portfolio_predictions_v1.json").read_bytes() == canonical(
        fixture
    )
    assert (
        STAGING / "portfolio_predictions_v1_receipt.json"
    ).read_bytes() == canonical(receipt)
    assert receipt["fixture_sha256"] == digest(canonical(fixture))
    assert len(receipt["response_sha256"]) == 7
    assert all(
        receipt["response_sha256"][row["scenario_family"]]
        == digest(canonical(row["response"]))
        for row in fixture["items"]
    )
    statuses = {
        row["response"]["probability_availability"]["status"]
        for row in fixture["items"]
    }
    assert statuses == {"available", "withheld"}
    for row in fixture["items"]:
        response = row["response"]
        assert response["target"] == "restricted_wait_minutes_15"
        assert response["unrestricted_wait_minutes"] is None
        assert (
            response["interval"]["point_model_id"]
            != response["standalone_xgboost"]["model_id"]
        )
        if response["probability_availability"]["status"] == "withheld":
            assert response["service_probabilities"] is None
            assert response["probability_availability"]["reason"]


@pytest.mark.frozen_artifacts
def test_fixture_matches_actual_api_for_available_and_withheld_states(
    tmp_path: Path,
) -> None:
    fixture, _ = build(ROOT)
    models = load_frozen_models(ROOT)
    with TestClient(
        create_app(
            Settings(database_path=tmp_path / "empty.sqlite3"),
            model_loader=lambda: models,
        )
    ) as client:
        for status in ("available", "withheld"):
            row = next(
                item
                for item in fixture["items"]
                if item["response"]["probability_availability"]["status"] == status
            )
            response = client.post("/api/v1/predictions/current", json=row["request"])
            assert response.status_code == 200
            assert response.json() == row["response"]


@pytest.mark.frozen_artifacts
def test_fixture_validation_rejects_identity_and_provenance_tampering() -> None:
    fixture, _ = build(ROOT)
    wrong_identity = deepcopy(fixture)
    wrong_identity["items"][0]["response"]["standalone_xgboost"]["model_id"] = "other"
    with pytest.raises(ValueError, match="identity"):
        validate_fixture(wrong_identity)
    wrong_provenance = deepcopy(fixture)
    wrong_provenance["items"][0]["simulation_seed"] = 1
    with pytest.raises(ValueError, match="provenance"):
        validate_fixture(wrong_provenance)
    wrong_availability = deepcopy(fixture)
    unavailable = next(
        row
        for row in wrong_availability["items"]
        if row["response"]["service_probabilities"] is None
    )
    unavailable["response"]["probability_availability"]["status"] = "available"
    with pytest.raises(ValueError, match="availability"):
        validate_fixture(wrong_availability)
    wrong_limitations = deepcopy(fixture)
    wrong_limitations["items"][0]["response"]["limitations"] = []
    with pytest.raises(ValueError, match="limitations"):
        validate_fixture(wrong_limitations)
