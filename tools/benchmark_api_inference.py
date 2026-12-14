"""Measure warm local API latency with controlled synthetic request states."""

import json
import statistics
import time

from fastapi.testclient import TestClient

from queueless.api.app import create_app
from queueless.api.settings import Settings

SAMPLE = {
    "arrival_time": "2026-12-14T12:00:00Z",
    "queue_length_at_arrival": 2,
    "active_counters": 3,
    "busy_counters_at_arrival": 2,
}


def measure(client: TestClient, path: str, payload: dict, repeats: int) -> dict:
    latencies = []
    for _ in range(repeats):
        start = time.perf_counter()
        response = client.post(path, json=payload)
        latencies.append((time.perf_counter() - start) * 1000)
        if response.status_code != 200:
            raise RuntimeError("verified inference unavailable during benchmark")
    return {
        "requests": repeats,
        "median_ms": statistics.median(latencies),
        "p95_ms": sorted(latencies)[int(0.95 * (repeats - 1))],
    }


def main() -> None:
    with TestClient(create_app(Settings(log_level="ERROR"))) as client:
        single_path = "/api/v1/predictions/current"
        batch_path = "/api/v1/predictions/current/batch"
        batch = {
            "items": [SAMPLE | {"queue_length_at_arrival": i % 8} for i in range(32)]
        }
        warm = client.post(single_path, json=SAMPLE)
        if warm.status_code != 200:
            raise RuntimeError("verified inference unavailable")
        client.post(batch_path, json=batch)
        result = {
            "input_scope": "controlled_synthetic",
            "sample_request": SAMPLE,
            "sample_response": warm.json(),
            "warm_single": measure(client, single_path, SAMPLE, 30),
            "warm_batch_32": measure(client, batch_path, batch, 20),
        }
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
