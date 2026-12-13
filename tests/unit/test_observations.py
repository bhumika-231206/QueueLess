from dataclasses import FrozenInstanceError, asdict, replace
from datetime import UTC, datetime, timedelta, timezone

import pytest

from queueless.domain import (
    ArrivalFeatures,
    ContractError,
    IncompleteReason,
    OutcomeStatus,
    QueueObservation,
    SourceType,
    extract_arrival_features,
)


def test_completed_durations(observation: QueueObservation) -> None:
    assert observation.waiting_time_minutes == 2
    assert observation.service_duration_minutes == 1
    assert observation.waiting_lower_bound_minutes is None
    assert observation.abandonment_duration_minutes is None
    assert observation.idle_counters_at_arrival == 0


def test_zero_duration_measurement(observation: QueueObservation) -> None:
    record = replace(
        observation,
        service_start_time=observation.arrival_time,
        service_end_time=observation.arrival_time,
    )
    assert record.waiting_time_minutes == record.service_duration_minutes == 0


def test_right_censored_wait(observation: QueueObservation) -> None:
    record = replace(
        observation,
        service_start_time=None,
        service_end_time=None,
        outcome_status=OutcomeStatus.WAITING,
        incomplete_reason=IncompleteReason.OBSERVATION_CUTOFF,
    )
    assert record.waiting_time_minutes is None
    assert record.service_duration_minutes is None
    assert record.waiting_lower_bound_minutes == 3


def test_in_service_wait_is_known(observation: QueueObservation) -> None:
    record = replace(
        observation,
        service_end_time=None,
        outcome_status=OutcomeStatus.IN_SERVICE,
        incomplete_reason=IncompleteReason.OBSERVATION_CUTOFF,
    )
    assert record.waiting_time_minutes == 2
    assert record.service_duration_minutes is None
    assert record.waiting_lower_bound_minutes is None


def test_abandonment_is_not_target_or_censoring(observation: QueueObservation) -> None:
    record = replace(
        observation,
        service_start_time=None,
        service_end_time=None,
        abandonment_time=observation.observation_end_time,
        outcome_status=OutcomeStatus.ABANDONED,
    )
    assert record.abandonment_duration_minutes == 3
    assert record.waiting_time_minutes is None
    assert record.waiting_lower_bound_minutes is None


@pytest.mark.parametrize("start_known", [False, True])
def test_missing_outcome_is_not_censoring(
    observation: QueueObservation, start_known: bool
) -> None:
    record = replace(
        observation,
        service_start_time=observation.service_start_time if start_known else None,
        service_end_time=None,
        outcome_status=OutcomeStatus.UNKNOWN,
        incomplete_reason=IncompleteReason.LOST_OBSERVATION,
    )
    assert record.waiting_lower_bound_minutes is None
    assert record.waiting_time_minutes == (2 if start_known else None)


def test_real_unknown_counts_stay_missing(observation: QueueObservation) -> None:
    record = replace(
        observation,
        source_type=SourceType.REAL,
        scenario_id=None,
        run_id=None,
        active_counters=None,
        busy_counters_at_arrival=None,
        queue_length_at_arrival=None,
    )
    assert record.idle_counters_at_arrival is None
    features = extract_arrival_features(record, prediction_time=record.arrival_time)
    assert features.active_counters is None
    assert features.queue_length_at_arrival is None


def test_zero_operational_counters_is_valid(observation: QueueObservation) -> None:
    record = replace(observation, active_counters=0, busy_counters_at_arrival=0)
    assert record.idle_counters_at_arrival == 0


@pytest.mark.parametrize(
    "field,value",
    [
        ("observation_id", ""),
        ("location_id", " location"),
        ("queue_length_at_arrival", -1),
        ("queue_length_at_arrival", True),
        ("queue_length_at_arrival", 1.2),
        ("active_counters", -1),
        ("active_counters", False),
        ("busy_counters_at_arrival", 2),
        ("busy_counters_at_arrival", -1),
        ("busy_counters_at_arrival", True),
        ("active_counters", None),
        ("queue_length_at_arrival", None),
        ("scenario_id", None),
        ("run_id", None),
        ("source_type", "synthetic"),
        ("source_type", "invented"),
        ("outcome_status", "completed"),
        ("schema_version", "2.0.0"),
        ("arrival_time", None),
        ("arrival_time", datetime(2026, 1, 1)),
        ("arrival_time", datetime(2026, 1, 1, tzinfo=timezone(timedelta(hours=1)))),
        ("service_start_time", datetime(2025, 1, 1, tzinfo=UTC)),
        ("service_start_time", datetime(2026, 1, 2, tzinfo=UTC)),
        ("service_end_time", datetime(2026, 1, 1, tzinfo=UTC)),
        ("service_end_time", None),
        ("service_start_time", None),
        ("observation_end_time", datetime(2025, 1, 1, tzinfo=UTC)),
        ("abandonment_time", datetime(2026, 1, 1, tzinfo=UTC)),
        ("incomplete_reason", IncompleteReason.CLOSING),
    ],
)
def test_invalid_observation(
    observation: QueueObservation, field: str, value: object
) -> None:
    with pytest.raises(ContractError):
        replace(observation, **{field: value})


@pytest.mark.parametrize(
    "status",
    [
        OutcomeStatus.WAITING,
        OutcomeStatus.IN_SERVICE,
        OutcomeStatus.UNKNOWN,
        OutcomeStatus.ABANDONED,
    ],
)
def test_invalid_status_transition(
    observation: QueueObservation, status: OutcomeStatus
) -> None:
    with pytest.raises(ContractError):
        replace(observation, outcome_status=status)


def test_real_cannot_reference_run(observation: QueueObservation) -> None:
    with pytest.raises(ContractError):
        replace(observation, source_type=SourceType.REAL)


def test_missing_required_field() -> None:
    with pytest.raises(TypeError):
        QueueObservation()


def test_immutable(observation: QueueObservation) -> None:
    with pytest.raises(FrozenInstanceError):
        observation.active_counters = 5


def test_feature_allowlist_and_outcome_independence(
    observation: QueueObservation,
) -> None:
    original = extract_arrival_features(
        observation, prediction_time=observation.arrival_time
    )
    altered = replace(
        observation,
        observation_id="other",
        service_start_time=observation.arrival_time,
        service_end_time=observation.arrival_time,
    )
    assert (
        extract_arrival_features(altered, prediction_time=altered.arrival_time)
        == original
    )
    assert set(asdict(original)) == {
        "arrival_time",
        "queue_length_at_arrival",
        "active_counters",
        "busy_counters_at_arrival",
    }


@pytest.mark.parametrize("minutes", [-60, -30, -15, 1])
def test_nonarrival_prediction_rejected(
    observation: QueueObservation, minutes: int
) -> None:
    with pytest.raises(ContractError, match="arrival features"):
        extract_arrival_features(
            observation,
            prediction_time=observation.arrival_time + timedelta(minutes=minutes),
        )


def test_arrival_features_validate_direct_construction(origin: datetime) -> None:
    with pytest.raises(ContractError):
        ArrivalFeatures(
            arrival_time=origin,
            queue_length_at_arrival=0,
            active_counters=0,
            busy_counters_at_arrival=1,
        )


def test_abandonment_before_arrival_is_rejected(observation: QueueObservation) -> None:
    with pytest.raises(ContractError, match="abandonment_time"):
        replace(
            observation,
            service_start_time=None,
            service_end_time=None,
            outcome_status=OutcomeStatus.ABANDONED,
            abandonment_time=observation.arrival_time - timedelta(seconds=1),
        )


def test_unconfirmed_wait_cannot_use_censoring_reason(
    observation: QueueObservation,
) -> None:
    with pytest.raises(ContractError, match="missingness reason"):
        replace(
            observation,
            service_start_time=None,
            service_end_time=None,
            outcome_status=OutcomeStatus.UNKNOWN,
            incomplete_reason=IncompleteReason.CLOSING,
        )
