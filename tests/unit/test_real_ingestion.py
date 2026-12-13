from dataclasses import replace
from datetime import timedelta
from pathlib import Path

import pytest

from queueless.data.csv_io import ObservationCSVWriter
from queueless.data.ingestion import CollectionSession, ingest_real_csv
from queueless.domain import (
    ContractError,
    QueueLocationConfig,
    QueueObservation,
    SourceType,
)


def test_header_only_template(
    location: QueueLocationConfig, observation: QueueObservation
) -> None:
    session = CollectionSession(
        session_id="fixture-session",
        location_id=location.location_id,
        start_time=observation.arrival_time,
        end_time=observation.observation_end_time,
        timestamp_precision_seconds=1,
        procedure_version="test-only",
        permission_reference="test-only-not-actual-permission",
    )
    path = Path(__file__).resolve().parents[2] / "templates/real_observations.csv"
    result = ingest_real_csv(
        path, session=session, location=location, created_at=session.end_time
    )
    assert result.observations == ()
    assert result.session.session_id == "fixture-session"


def test_ingestion_rejects_simulated_source(
    tmp_path: Path, location: QueueLocationConfig, observation: QueueObservation
) -> None:
    session = CollectionSession(
        session_id="fixture",
        location_id=location.location_id,
        start_time=observation.arrival_time,
        end_time=observation.observation_end_time,
        timestamp_precision_seconds=1,
        procedure_version="test",
        permission_reference="test",
    )
    path = tmp_path / "fixture.csv"
    writer = ObservationCSVWriter(path)
    writer.write((observation,))
    writer.close()
    with pytest.raises(ContractError, match="synthetic"):
        ingest_real_csv(
            path, session=session, location=location, created_at=session.end_time
        )
    # Explicitly labeled unit fixture, never a real-world observation or dataset.
    fixture = replace(
        observation, source_type=SourceType.REAL, scenario_id=None, run_id=None
    )
    writer = ObservationCSVWriter(path)
    writer.write((fixture,))
    writer.close()
    result = ingest_real_csv(
        path, session=session, location=location, created_at=session.end_time
    )
    assert result.observations == (fixture,)
    with pytest.raises(ContractError, match="session"):
        ingest_real_csv(
            path,
            session=replace(
                session, start_time=session.start_time + timedelta(seconds=1)
            ),
            location=location,
            created_at=session.end_time,
        )
