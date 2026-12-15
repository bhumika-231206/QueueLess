"""Compare controlled Windows frozen inference with local Linux Compose API."""

import json
from datetime import UTC, datetime
from urllib.request import Request, urlopen

from queueless.ml.serving import load_frozen_models
from queueless.services.prediction import ArrivalState, PredictionService

URL = "http://127.0.0.1:8080/api/v1/predictions/current"


def main() -> None:
    service = PredictionService(load_frozen_models())
    for queue, active, busy, timestamp in (
        (4, 3, 3, "2026-01-15T12:03:00Z"),
        (2, 3, 2, "2026-12-14T12:00:00Z"),
    ):
        payload = {
            "arrival_time": timestamp,
            "queue_length_at_arrival": queue,
            "active_counters": active,
            "busy_counters_at_arrival": busy,
        }
        request = Request(
            URL,
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=15) as response:
            remote = json.load(response)
        local = service.predict(
            [
                ArrivalState(
                    datetime.fromisoformat(timestamp.replace("Z", "+00:00")).astimezone(
                        UTC
                    ),
                    queue,
                    active,
                    busy,
                )
            ]
        )[0]
        if (
            remote["standalone_xgboost"]["restricted_wait_minutes_15"]
            != local.point_minutes
            or remote["interval"]["point_restricted_wait_minutes_15"]
            != local.interval_point_minutes
            or remote["interval"]["lower_minutes"] != local.lower_minutes
            or remote["interval"]["upper_minutes"] != local.upper_minutes
            or remote["probability_availability"]["status"] != local.probability_status
            or remote["probability_availability"]["reason"] != local.probability_reason
        ):
            raise AssertionError("Windows/Linux guarded prediction parity failed")
        if local.probabilities is None:
            if remote["service_probabilities"] is not None:
                raise AssertionError("withheld probabilities leaked from container")
        else:
            if (
                tuple(
                    remote["service_probabilities"][f"service_within_{h}"]
                    for h in (5, 15, 30)
                )
                != local.probabilities
            ):
                raise AssertionError("Windows/Linux probability parity failed")
        print(
            f"Exact Windows/Linux guarded parity: queue={queue}, status={local.probability_status}"
        )


if __name__ == "__main__":
    main()
