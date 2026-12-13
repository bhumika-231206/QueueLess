"""Small in-memory contract examples, not generated datasets or measurements."""

from datetime import UTC, datetime, timedelta

import pytest

from queueless.domain import (
    ArrivalRateSegment,
    DatasetProvenance,
    OutcomeStatus,
    QueueLocationConfig,
    QueueObservation,
    ScenarioKind,
    SeedStream,
    ServiceCounterConfig,
    ServiceDistribution,
    ServiceTimeConfig,
    SimulationRunMetadata,
    SimulationScenario,
    SoftwareVersion,
    SourceType,
)


@pytest.fixture
def origin() -> datetime:
    return datetime(2026, 1, 1, tzinfo=UTC)


@pytest.fixture
def location() -> QueueLocationConfig:
    return QueueLocationConfig(
        location_id="cafeteria",
        timezone_label="Asia/Kolkata",
        counters=(
            ServiceCounterConfig(
                counter_id="counter-1",
                service_time=ServiceTimeConfig(
                    distribution=ServiceDistribution.EXPONENTIAL, mean_seconds=60
                ),
            ),
        ),
    )


@pytest.fixture
def scenario(location: QueueLocationConfig) -> SimulationScenario:
    return SimulationScenario(
        scenario_id="weekday",
        kind=ScenarioKind.NORMAL_WEEKDAY,
        location=location,
        duration_seconds=3600,
        arrival_segments=(
            ArrivalRateSegment(
                start_seconds=0, end_seconds=3600, arrivals_per_minute=0.5
            ),
        ),
    )


@pytest.fixture
def run(scenario: SimulationScenario, origin: datetime) -> SimulationRunMetadata:
    return SimulationRunMetadata(
        run_id="run-1",
        scenario_id=scenario.scenario_id,
        location_id=scenario.location.location_id,
        replication_index=0,
        simulated_start_time=origin,
        simulated_end_time=origin + timedelta(hours=1),
        executed_at=origin,
        master_seed=42,
        streams=(
            SeedStream(name="arrivals", seed=100),
            SeedStream(name="service", seed=200),
        ),
        configuration_fingerprint=scenario.configuration_fingerprint(),
        code_revision="test-fixture-only",
        code_dirty=True,
        python_version="3.12.10",
        software_versions=(SoftwareVersion(name="queueless", version="0.1.0"),),
    )


@pytest.fixture
def observation(origin: datetime) -> QueueObservation:
    return QueueObservation(
        observation_id="obs-1",
        location_id="cafeteria",
        arrival_time=origin,
        service_start_time=origin + timedelta(minutes=2),
        service_end_time=origin + timedelta(minutes=3),
        observation_end_time=origin + timedelta(minutes=3),
        queue_length_at_arrival=2,
        active_counters=1,
        busy_counters_at_arrival=1,
        source_type=SourceType.SYNTHETIC,
        outcome_status=OutcomeStatus.COMPLETED,
        scenario_id="weekday",
        run_id="run-1",
    )


@pytest.fixture
def provenance(origin: datetime) -> DatasetProvenance:
    return DatasetProvenance(
        dataset_id="contract-example",
        source_type=SourceType.SYNTHETIC,
        created_at=origin + timedelta(days=1),
        method="Handwritten unit-test fixture; no simulation executed",
        privacy_note="No personal identifiers",
        run_ids=("run-1",),
    )
