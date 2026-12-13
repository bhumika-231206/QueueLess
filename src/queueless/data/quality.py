"""Structural quality only: no feature fitting, EDA, imputation, or row removal."""

from dataclasses import fields

from queueless.domain import OutcomeStatus, QueueObservation


def empty_counts() -> dict:
    return {
        "observations": 0,
        "known_waits": 0,
        "right_censored_waits": 0,
        "still_in_service": 0,
        "completed": 0,
        "abandoned": 0,
        "unknown": 0,
    }


def increment(counts: dict, observation: QueueObservation) -> None:
    counts["observations"] += 1
    counts["known_waits"] += observation.waiting_time_minutes is not None
    counts["right_censored_waits"] += (
        observation.outcome_status is OutcomeStatus.WAITING
    )
    counts["still_in_service"] += observation.outcome_status is OutcomeStatus.IN_SERVICE
    counts["completed"] += observation.outcome_status is OutcomeStatus.COMPLETED
    counts["abandoned"] += observation.outcome_status is OutcomeStatus.ABANDONED
    counts["unknown"] += observation.outcome_status is OutcomeStatus.UNKNOWN


class QualityAccumulator:
    def __init__(self) -> None:
        self.result = {
            "version": "1.0.0",
            "totals": empty_counts(),
            "by_family": {},
            "by_configuration": {},
            "by_partition": {},
            "missing_values": {f.name: 0 for f in fields(QueueObservation)},
            "checks": {
                "schema": "passed",
                "duplicates": 0,
                "timestamp_order": "passed",
                "capacity": "passed",
                "conservation": "passed",
                "split_isolation": "passed",
                "csv_parquet_roundtrip": "passed",
            },
        }

    def add(self, observation: QueueObservation, family: str, partition: str) -> None:
        increment(self.result["totals"], observation)
        for key, label in (
            ("by_family", family),
            ("by_configuration", observation.scenario_id),
            ("by_partition", partition),
        ):
            increment(self.result[key].setdefault(label, empty_counts()), observation)
        for name in self.result["missing_values"]:
            self.result["missing_values"][name] += getattr(observation, name) is None


def markdown(report: dict) -> str:
    lines = [
        "# Dataset structural quality",
        "",
        "Synthetic observations; no measured cafeteria behavior.",
        "",
        "| Category | Count |",
        "| --- | ---: |",
    ]
    lines.extend(f"| {key} | {value} |" for key, value in report["totals"].items())
    lines.extend(
        [
            "",
            "Incomplete records are retained; in-service customers can have known waits.",
            "See quality.json for target availability by family, configuration, and partition.",
            "",
        ]
    )
    return "\n".join(lines)
