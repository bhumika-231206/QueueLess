from dataclasses import replace
from datetime import datetime, timedelta

import pytest

from queueless.domain import (
    ContractError,
    DatasetProvenance,
    SeedStream,
    SimulationRunMetadata,
    SourceType,
)


@pytest.mark.parametrize(
    "field,value",
    [
        ("run_id", ""),
        ("replication_index", -1),
        ("replication_index", True),
        ("master_seed", -1),
        ("master_seed", 2**128),
        ("code_dirty", 1),
        ("configuration_fingerprint", "not-sha256"),
        ("schema_version", "0.0.0"),
        ("software_versions", ()),
        ("streams", ()),
        (
            "streams",
            (SeedStream(name="arrivals", seed=1), SeedStream(name="service", seed=1)),
        ),
        (
            "streams",
            (SeedStream(name="arrivals", seed=1), SeedStream(name="arrivals", seed=2)),
        ),
    ],
)
def test_invalid_run_metadata(
    run: SimulationRunMetadata, field: str, value: object
) -> None:
    with pytest.raises(ContractError):
        replace(run, **{field: value})


def test_run_time_order(run: SimulationRunMetadata) -> None:
    with pytest.raises(ContractError):
        replace(run, simulated_end_time=run.simulated_start_time)


def test_simulated_clock_may_be_after_execution(run: SimulationRunMetadata) -> None:
    assert replace(
        run,
        simulated_start_time=run.simulated_start_time + timedelta(days=365),
        simulated_end_time=run.simulated_end_time + timedelta(days=365),
    )


def test_real_provenance(provenance: DatasetProvenance) -> None:
    assert replace(provenance, source_type=SourceType.REAL, run_ids=())


@pytest.mark.parametrize(
    "field,value",
    [
        ("dataset_id", ""),
        ("source_type", "real"),
        ("run_ids", ()),
        ("run_ids", ("r", "r")),
        ("privacy_note", ""),
        ("schema_version", "2.0.0"),
        ("created_at", datetime(2026, 1, 1)),
    ],
)
def test_invalid_provenance(
    provenance: DatasetProvenance, field: str, value: object
) -> None:
    with pytest.raises(ContractError):
        replace(provenance, **{field: value})
