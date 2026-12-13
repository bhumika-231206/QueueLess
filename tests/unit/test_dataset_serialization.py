import csv
from dataclasses import replace
from pathlib import Path

import pytest

from queueless.data.csv_io import OBSERVATION_COLUMNS, ObservationCSVWriter, read_csv
from queueless.data.parquet_io import ObservationParquetWriter, read_parquet
from queueless.data.quality import QualityAccumulator
from queueless.data.serialization import decode, encode
from queueless.domain import (
    ContractError,
    IncompleteReason,
    OutcomeStatus,
    QueueObservation,
    SourceType,
)


@pytest.fixture
def all_outcomes(observation: QueueObservation) -> tuple[QueueObservation, ...]:
    base = replace(observation, observation_id='unicode-α,"quoted"')
    waiting = replace(
        base,
        observation_id="waiting",
        outcome_status=OutcomeStatus.WAITING,
        service_start_time=None,
        service_end_time=None,
        incomplete_reason=IncompleteReason.OBSERVATION_CUTOFF,
    )
    in_service = replace(
        base,
        observation_id="serving",
        outcome_status=OutcomeStatus.IN_SERVICE,
        service_end_time=None,
        incomplete_reason=IncompleteReason.CLOSING,
    )
    abandoned = replace(
        base,
        observation_id="abandoned",
        outcome_status=OutcomeStatus.ABANDONED,
        service_start_time=None,
        service_end_time=None,
        abandonment_time=base.observation_end_time,
    )
    unknown = replace(
        waiting,
        observation_id="unknown",
        outcome_status=OutcomeStatus.UNKNOWN,
        incomplete_reason=IncompleteReason.UNMEASURED,
    )
    return base, waiting, in_service, abandoned, unknown


@pytest.mark.parametrize("format_name", ["csv", "parquet"])
def test_all_outcome_roundtrips(
    tmp_path: Path, all_outcomes: tuple, format_name: str
) -> None:
    writer_type, reader = (
        (ObservationCSVWriter, read_csv)
        if format_name == "csv"
        else (ObservationParquetWriter, read_parquet)
    )
    path = tmp_path / ("observations." + format_name)
    writer = writer_type(path)
    writer.write(all_outcomes)
    writer.close()
    assert tuple(reader(path)) == all_outcomes


@pytest.mark.parametrize("format_name", ["csv", "parquet"])
def test_empty_and_nullable_roundtrip(
    tmp_path: Path, observation: QueueObservation, format_name: str
) -> None:
    writer_type, reader = (
        (ObservationCSVWriter, read_csv)
        if format_name == "csv"
        else (ObservationParquetWriter, read_parquet)
    )
    for rows in (
        (),
        (
            replace(
                observation,
                source_type=SourceType.REAL,
                scenario_id=None,
                run_id=None,
                queue_length_at_arrival=None,
                active_counters=None,
                busy_counters_at_arrival=None,
            ),
        ),
    ):
        path = tmp_path / ("observations." + format_name)
        writer = writer_type(path)
        writer.write(rows)
        writer.close()
        assert tuple(reader(path)) == rows


def test_target_availability_is_not_completion(all_outcomes: tuple) -> None:
    quality = QualityAccumulator()
    for row in all_outcomes:
        quality.add(row, "test-fixture", "train")
    assert quality.result["totals"] == {
        "observations": 5,
        "known_waits": 2,
        "right_censored_waits": 1,
        "still_in_service": 1,
        "completed": 1,
        "abandoned": 1,
        "unknown": 1,
    }


@pytest.mark.parametrize(
    "field,value",
    [
        ("active_counters", "1.0"),
        ("active_counters", "True"),
        ("active_counters", "01"),
        ("source_type", "fake"),
        ("arrival_time", "2026-01-01T00:00:00.0000001Z"),
        ("schema_version", "2.0.0"),
    ],
)
def test_invalid_csv_cells(
    tmp_path: Path, observation: QueueObservation, field: str, value: str
) -> None:
    raw = encode(observation)
    raw[field] = value
    path = tmp_path / "bad.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=OBSERVATION_COLUMNS)
        writer.writeheader()
        writer.writerow(raw)
    with pytest.raises(ContractError):
        tuple(read_csv(path))


def test_duplicate_csv_headers(tmp_path: Path) -> None:
    path = tmp_path / "bad.csv"
    path.write_text("observation_id,observation_id\n")
    with pytest.raises(ContractError):
        tuple(read_csv(path))


def test_json_observation_roundtrip(observation: QueueObservation) -> None:
    assert decode(QueueObservation, encode(observation)) == observation
