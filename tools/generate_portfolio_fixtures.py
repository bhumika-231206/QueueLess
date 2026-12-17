"""Generate private, deterministic static-portfolio prediction fixtures.

Run only with the trusted local frozen artifacts. Output stays under ignored artifacts/.
"""

import argparse
import hashlib
import json
from pathlib import Path

from queueless.api.app import LIMITATIONS, _response
from queueless.api.contracts import PredictionRequest, PredictionResponse
from queueless.domain import ScenarioKind
from queueless.ml.contracts import feature_identity
from queueless.ml.features import FEATURE_VERSION
from queueless.ml.serving import (
    EXPECTED_HASHES,
    PROTOCOL_SHA256,
    ROOT,
    load_frozen_models,
)
from queueless.services.consistency import assess
from queueless.services.prediction import (
    INTERVAL_ID,
    POINT_ID,
    SURVIVAL_ID,
    ArrivalState,
    PredictionService,
)
from queueless.simulation.scenarios import make_scenario

SCHEMA_VERSION = "portfolio_predictions_v1"
GENERATOR_VERSION = "phase8b1_v1"
STAGING = ROOT / "artifacts/portfolio/phase8b1"
SOURCE_FILES = (
    "tools/generate_portfolio_fixtures.py",
    "src/queueless/ml/serving.py",
    "src/queueless/ml/features.py",
    "src/queueless/services/prediction.py",
    "src/queueless/services/consistency.py",
    "src/queueless/api/app.py",
    "src/queueless/simulation/scenarios.py",
)

# Curated fictional states, not simulator observations or research dataset rows.
CASES = (
    ("normal_weekday", "2026-01-15T12:00:00Z", 2, 3, 2),
    ("lunch_rush", "2026-01-15T12:15:00Z", 6, 3, 3),
    ("quiet_afternoon", "2026-01-15T15:00:00Z", 0, 3, 1),
    ("arrival_burst", "2026-01-15T12:05:00Z", 8, 3, 3),
    ("counter_breakdown", "2026-01-15T12:30:00Z", 5, 2, 2),
    ("understaffing", "2026-01-15T12:00:00Z", 4, 2, 2),
    ("weekend", "2026-01-17T13:00:00Z", 3, 3, 3),
)


def canonical(value: object) -> bytes:
    """Stable UTF-8 JSON with finite numeric values only."""
    return (
        json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def inputs() -> list[dict]:
    """Validate exact prediction-time states; do not infer future queue states."""
    rows = []
    for kind, timestamp, queue, active, busy in CASES:
        request = PredictionRequest.model_validate(
            {
                "arrival_time": timestamp,
                "queue_length_at_arrival": queue,
                "active_counters": active,
                "busy_counters_at_arrival": busy,
            }
        )
        rows.append(
            {
                "scenario_family": ScenarioKind(kind).value,
                "scenario_configuration_fingerprint": make_scenario(
                    ScenarioKind(kind)
                ).configuration_fingerprint(),
                "input_kind": "curated_fictional_arrival_state",
                "simulation_seed": None,
                "request": request.model_dump(mode="json"),
            }
        )
    return rows


def validate_fixture(fixture: dict) -> None:
    """Reject altered schema, identities, provenance, or guarded responses."""
    if set(fixture) != {"schema_version", "generator_version", "source_type", "items"}:
        raise ValueError("unexpected fixture schema")
    if (
        fixture["schema_version"] != SCHEMA_VERSION
        or fixture["generator_version"] != GENERATOR_VERSION
    ):
        raise ValueError("unsupported fixture version")
    if fixture["source_type"] != "synthetic_curated" or len(fixture["items"]) != len(
        ScenarioKind
    ):
        raise ValueError("invalid fixture provenance or family count")
    seen = set()
    for item in fixture["items"]:
        if set(item) != {
            "scenario_family",
            "scenario_configuration_fingerprint",
            "input_kind",
            "simulation_seed",
            "request",
            "response",
        }:
            raise ValueError("unexpected fixture item schema")
        kind = ScenarioKind(item["scenario_family"])
        if (
            kind in seen
            or item["scenario_configuration_fingerprint"]
            != make_scenario(kind).configuration_fingerprint()
        ):
            raise ValueError("duplicate family or configuration mismatch")
        seen.add(kind)
        if (
            item["input_kind"] != "curated_fictional_arrival_state"
            or item["simulation_seed"] is not None
        ):
            raise ValueError("invalid input provenance")
        PredictionRequest.model_validate(item["request"])
        response = PredictionResponse.model_validate(item["response"])
        if (
            response.limitations != LIMITATIONS
            or response.source_scope != "synthetic_research"
        ):
            raise ValueError("scientific limitations mismatch")
        if (
            response.standalone_xgboost.model_id != POINT_ID
            or response.standalone_xgboost.artifact_sha256 != EXPECTED_HASHES["xgboost"]
            or response.interval.point_model_id != INTERVAL_ID
            or response.interval.artifact_sha256
            != EXPECTED_HASHES["interval_point_and_bounds"]
            or response.feature_version != FEATURE_VERSION
        ):
            raise ValueError("model identity mismatch")
        probabilities = response.service_probabilities
        availability = response.probability_availability
        if (probabilities is None) != (availability.status == "withheld"):
            raise ValueError("probability availability mismatch")
        if probabilities is None:
            if availability.reason is None:
                raise ValueError("missing withholding reason")
            if (
                availability.reason == "standalone_point_incompatible"
                and response.standalone_probability_consistency.status != "incompatible"
            ):
                raise ValueError("withholding reason mismatch")
        else:
            values = (
                probabilities.service_within_5,
                probabilities.service_within_15,
                probabilities.service_within_30,
            )
            if (
                probabilities.model_id != SURVIVAL_ID
                or probabilities.artifact_sha256 != EXPECTED_HASHES["coherent"]
                or availability.reason is not None
                or response.standalone_probability_consistency.status != "compatible"
                or assess(
                    response.standalone_xgboost.restricted_wait_minutes_15, values
                ).status
                != "compatible"
            ):
                raise ValueError("incompatible available probabilities")
    if seen != set(ScenarioKind):
        raise ValueError("missing scenario family")


def build(root: Path = ROOT) -> tuple[dict, dict]:
    """Verify frozen artifacts before deserialization and replay existing service logic."""
    models = load_frozen_models(root)
    service = PredictionService(models)
    items = []
    for row in inputs():
        request = PredictionRequest.model_validate(row["request"])
        state = ArrivalState(
            request.arrival_time,
            request.queue_length_at_arrival,
            request.active_counters,
            request.busy_counters_at_arrival,
        )
        prediction = service.predict([state])[0]
        response = _response(prediction, service).model_dump(mode="json")
        items.append({**row, "response": response})
    fixture = {
        "schema_version": SCHEMA_VERSION,
        "generator_version": GENERATOR_VERSION,
        "source_type": "synthetic_curated",
        "items": items,
    }
    validate_fixture(fixture)
    receipt = {
        "schema_version": SCHEMA_VERSION,
        "generator_version": GENERATOR_VERSION,
        "source_type": "synthetic_curated",
        "input_definitions": inputs(),
        "input_sha256": digest(canonical(inputs())),
        "model_artifact_sha256": EXPECTED_HASHES,
        "feature_sha256": feature_identity(),
        "phase3d_protocol_sha256": PROTOCOL_SHA256,
        "source_sha256": {
            name: digest((root / name).read_bytes()) for name in SOURCE_FILES
        },
        "response_sha256": {
            row["scenario_family"]: digest(canonical(row["response"])) for row in items
        },
        "fixture_sha256": digest(canonical(fixture)),
        "publication_authorized": False,
    }
    return fixture, receipt


def write_staged(output: Path = STAGING, root: Path = ROOT) -> tuple[Path, Path]:
    fixture, receipt = build(root)
    output.mkdir(parents=True, exist_ok=True)
    fixture_path = output / "portfolio_predictions_v1.json"
    receipt_path = output / "portfolio_predictions_v1_receipt.json"
    fixture_path.write_bytes(canonical(fixture))
    receipt_path.write_bytes(canonical(receipt))
    if digest(fixture_path.read_bytes()) != receipt["fixture_sha256"]:
        raise ValueError("staged fixture checksum mismatch")
    return fixture_path, receipt_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--verify",
        action="store_true",
        help="compare staged bytes with deterministic replay",
    )
    args = parser.parse_args()
    if args.verify:
        fixture, receipt = build()
        if (STAGING / "portfolio_predictions_v1.json").read_bytes() != canonical(
            fixture
        ) or (
            STAGING / "portfolio_predictions_v1_receipt.json"
        ).read_bytes() != canonical(receipt):
            raise SystemExit("deterministic replay mismatch")
        print("deterministic replay verified")
    else:
        paths = write_staged()
        print("staged ignored portfolio fixtures:", *(path.name for path in paths))


if __name__ == "__main__":
    main()
