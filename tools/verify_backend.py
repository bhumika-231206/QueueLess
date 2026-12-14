"""Controlled local backend workflow; prints evidence without retaining credentials."""

import argparse
import json
import secrets
from pathlib import Path

from fastapi.testclient import TestClient

from queueless.analysis.contracts import Scope
from queueless.api.app import create_app
from queueless.api.settings import Settings
from queueless.data.manifests import file_hash
from queueless.ml.serving import ARTIFACTS, EXPECTED_HASHES, PROTOCOL_SHA256, ROOT


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--database", type=Path, required=True)
    args = parser.parse_args()
    if not args.database.is_file():
        parser.error("initialize and seed the synthetic demo database explicitly")
    token = secrets.token_urlsafe(48)
    settings = Settings(database_path=args.database, operator_token=token)
    with TestClient(create_app(settings)) as client:
        ready = client.get("/api/v1/ready")
        location = client.get("/api/v1/locations/demo_canteen")
        status = client.get("/api/v1/locations/demo_canteen/queue-status")
        state = {
            "arrival_time": "2026-01-15T12:03:00Z",
            "queue_length_at_arrival": 4,
            "active_counters": 3,
            "busy_counters_at_arrival": 3,
        }
        first = client.post("/api/v1/predictions/current", json=state)
        replay = client.post("/api/v1/predictions/current", json=state)
        analytics = client.get(
            "/api/v1/locations/demo_canteen/analytics",
            params={
                "start": "2026-01-15T12:00:00Z",
                "end": "2026-01-15T13:00:00Z",
                "bucket_minutes": 15,
            },
            headers={"Authorization": f"Bearer {token}"},
        )
    statuses = {
        "ready": ready.status_code,
        "location": location.status_code,
        "queue_status": status.status_code,
        "prediction": first.status_code,
        "analytics": analytics.status_code,
    }
    if any(code != 200 for code in statuses.values()):
        raise RuntimeError(f"workflow failed: {statuses}")
    hashes = {
        name: file_hash(ROOT / "artifacts/ml" / relative)
        for name, relative in ARTIFACTS.items()
    }
    if hashes != EXPECTED_HASHES:
        raise RuntimeError("frozen artifact hash mismatch")
    if file_hash(ROOT / "configs/evaluation/phase3d_v1.json") != PROTOCOL_SHA256:
        raise RuntimeError("frozen protocol hash mismatch")
    protected = {}
    for partition in ("id_test", "ood_test"):
        try:
            Scope(partition=partition)
        except ValueError:
            protected[partition] = "rejected"
        else:
            raise RuntimeError(f"development scope accepted {partition}")
    output = {
        "statuses": statuses,
        "location_kind": location.json()["location_kind"],
        "queue_source_type": status.json()["latest"]["source_type"],
        "queue_freshness": status.json()["freshness_status"],
        "prediction": first.json(),
        "prediction_replay_equal": first.json() == replay.json(),
        "analytics": analytics.json(),
        "artifact_sha256": hashes,
        "protocol_sha256": PROTOCOL_SHA256,
        "protected_development_scope": protected,
    }
    if not output["prediction_replay_equal"]:
        raise RuntimeError("controlled inference replay mismatch")
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
