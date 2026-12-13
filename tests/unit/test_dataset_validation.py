from dataclasses import replace
from datetime import timedelta

import pytest

from queueless.data import validate_dataset
from queueless.domain import (
    ClosingPolicy,
    ContractError,
    DatasetProvenance,
    IncompleteReason,
    OutcomeStatus,
    QueueLocationConfig,
    QueueObservation,
    SeedStream,
    SimulationRunMetadata,
    SimulationScenario,
    SourceType,
)


@pytest.fixture
def context(
    provenance: DatasetProvenance,
    location: QueueLocationConfig,
    scenario: SimulationScenario,
    run: SimulationRunMetadata,
) -> dict[str, object]:
    return {
        "provenance": provenance,
        "locations": (location,),
        "scenarios": (scenario,),
        "runs": (run,),
    }


def test_valid_and_empty_dataset(
    observation: QueueObservation, context: dict[str, object]
) -> None:
    validate_dataset((observation,), **context)
    validate_dataset((), **context)


def test_duplicate_observation(
    observation: QueueObservation, context: dict[str, object]
) -> None:
    with pytest.raises(ContractError, match="observation_id"):
        validate_dataset((observation, observation), **context)


@pytest.mark.parametrize(
    "field,value",
    [
        ("location_id", "missing"),
        ("run_id", "missing"),
        ("scenario_id", "missing"),
        ("active_counters", 2),
    ],
)
def test_invalid_observation_link(
    observation: QueueObservation, context: dict[str, object], field: str, value: object
) -> None:
    with pytest.raises(ContractError):
        validate_dataset((replace(observation, **{field: value}),), **context)


@pytest.mark.parametrize(
    "field,value",
    [
        ("location_id", "other"),
        ("scenario_id", "other"),
        ("configuration_fingerprint", "0" * 64),
    ],
)
def test_invalid_run_link(
    observation: QueueObservation,
    context: dict[str, object],
    run: SimulationRunMetadata,
    field: str,
    value: object,
) -> None:
    with pytest.raises(ContractError):
        validate_dataset(
            (observation,), **{**context, "runs": (replace(run, **{field: value}),)}
        )


@pytest.mark.parametrize("collection", ["locations", "scenarios", "runs"])
def test_duplicate_manifest_ids(context: dict[str, object], collection: str) -> None:
    with pytest.raises(ContractError):
        validate_dataset((), **{**context, collection: context[collection] * 2})


def test_missing_manifest_run(context: dict[str, object]) -> None:
    with pytest.raises(ContractError, match="manifest"):
        validate_dataset((), **{**context, "runs": ()})


def test_location_configuration_mismatch(
    context: dict[str, object], location: QueueLocationConfig
) -> None:
    with pytest.raises(ContractError, match="configuration mismatch"):
        validate_dataset(
            (), **{**context, "locations": (replace(location, timezone_label="UTC"),)}
        )


def test_run_horizon(context: dict[str, object], run: SimulationRunMetadata) -> None:
    with pytest.raises(ContractError, match="horizon"):
        validate_dataset(
            (),
            **{
                **context,
                "runs": (
                    replace(
                        run,
                        simulated_end_time=run.simulated_end_time
                        + timedelta(seconds=1),
                    ),
                ),
            },
        )


def test_arrival_at_closing_rejected(
    observation: QueueObservation,
    context: dict[str, object],
    run: SimulationRunMetadata,
) -> None:
    record = replace(
        observation,
        arrival_time=run.simulated_end_time,
        service_start_time=run.simulated_end_time,
        service_end_time=run.simulated_end_time,
        observation_end_time=run.simulated_end_time,
    )
    with pytest.raises(ContractError, match="admission window"):
        validate_dataset((record,), **context)


def test_closing_censoring(
    observation: QueueObservation,
    context: dict[str, object],
    run: SimulationRunMetadata,
) -> None:
    record = replace(
        observation,
        service_start_time=None,
        service_end_time=None,
        observation_end_time=run.simulated_end_time,
        outcome_status=OutcomeStatus.WAITING,
        incomplete_reason=IncompleteReason.CLOSING,
    )
    validate_dataset((record,), **context)
    with pytest.raises(ContractError, match="closing cutoff"):
        validate_dataset(
            (
                replace(
                    record,
                    observation_end_time=run.simulated_end_time - timedelta(seconds=1),
                ),
            ),
            **context,
        )


def test_observation_beyond_run(
    observation: QueueObservation,
    context: dict[str, object],
    run: SimulationRunMetadata,
) -> None:
    with pytest.raises(ContractError, match="beyond run"):
        validate_dataset(
            (
                replace(
                    observation,
                    observation_end_time=run.simulated_end_time + timedelta(seconds=1),
                ),
            ),
            **context,
        )


def test_drain_horizon(
    context: dict[str, object], scenario: SimulationScenario, run: SimulationRunMetadata
) -> None:
    draining = replace(
        scenario, closing_policy=ClosingPolicy.DRAIN, max_drain_seconds=60
    )
    draining_run = replace(
        run,
        configuration_fingerprint=draining.configuration_fingerprint(),
        simulated_end_time=run.simulated_end_time + timedelta(seconds=30),
    )
    validate_dataset(
        (), **{**context, "scenarios": (draining,), "runs": (draining_run,)}
    )


def test_independent_replications(
    context: dict[str, object],
    run: SimulationRunMetadata,
    provenance: DatasetProvenance,
) -> None:
    second = replace(
        run,
        run_id="run-2",
        replication_index=1,
        streams=(
            SeedStream(name="arrivals", seed=101),
            SeedStream(name="service", seed=201),
        ),
    )
    expanded = {
        **context,
        "provenance": replace(provenance, run_ids=("run-1", "run-2")),
        "runs": (run, second),
    }
    validate_dataset((), **expanded)
    with pytest.raises(ContractError, match="reused replication stream"):
        validate_dataset(
            (), **{**expanded, "runs": (run, replace(second, streams=run.streams))}
        )
    with pytest.raises(ContractError, match="duplicate replication"):
        validate_dataset(
            (), **{**expanded, "runs": (run, replace(second, replication_index=0))}
        )


def test_real_dataset(
    observation: QueueObservation,
    provenance: DatasetProvenance,
    location: QueueLocationConfig,
) -> None:
    record = replace(
        observation, source_type=SourceType.REAL, scenario_id=None, run_id=None
    )
    real = replace(provenance, source_type=SourceType.REAL, run_ids=())
    validate_dataset((record,), provenance=real, locations=(location,))
    with pytest.raises(ContractError, match="source mismatch"):
        validate_dataset((observation,), provenance=real, locations=(location,))
    with pytest.raises(ContractError, match="predates observation"):
        validate_dataset(
            (record,),
            provenance=replace(real, created_at=record.arrival_time),
            locations=(location,),
        )


def test_dataset_cannot_predate_execution(
    context: dict[str, object],
    run: SimulationRunMetadata,
    provenance: DatasetProvenance,
) -> None:
    with pytest.raises(ContractError, match="predates execution"):
        validate_dataset(
            (),
            **{
                **context,
                "provenance": replace(
                    provenance, created_at=run.executed_at - timedelta(seconds=1)
                ),
            },
        )
