"""Analysis audit: preserve the established prediction-time allowlist."""

from dataclasses import fields

from queueless.domain.observations import ArrivalFeatures

ARRIVAL_FIELDS = frozenset(
    {
        "arrival_time",
        "queue_length_at_arrival",
        "active_counters",
        "busy_counters_at_arrival",
    }
)


def audit() -> dict:
    actual = {f.name for f in fields(ArrivalFeatures)}
    if actual != ARRIVAL_FIELDS:
        raise ValueError("arrival allowlist changed")
    return {
        "arrival_fields": sorted(actual),
        "forecast_rule": "Only measurements/history available at origin; no future realized state",
        "prohibited": [
            "wait",
            "service",
            "rho",
            "arrival_rate",
            "capacity_rate",
            "scenario_id",
            "run_id",
            "variant",
            "seed",
            "fingerprint",
        ],
    }
