"""Run-level assignments are declared before observing simulated outcomes."""

import csv
from pathlib import Path

from queueless.data.configuration import GenerationConfig
from queueless.domain import SimulationRunMetadata
from queueless.domain.validation import require
from queueless.simulation.random_streams import stream_manifest

COLUMNS = ("run_id", "scenario_id", "replication_index", "partition")


def assignment_rows(
    config: GenerationConfig, runs: tuple[SimulationRunMetadata, ...]
) -> list[dict]:
    require(len(runs) == len(config.runs), "run schedule length mismatch")
    seen: set[int] = set()
    rows = []
    for planned, actual in zip(config.runs, runs, strict=True):
        require(
            actual.scenario_id == planned.scenario_id
            and actual.replication_index == planned.replication_index,
            "run schedule mismatch",
        )
        require(
            actual.master_seed == config.master_seed
            and actual.simulated_start_time == config.origin,
            "seed/origin mismatch",
        )
        require(
            actual.streams
            == stream_manifest(config.master_seed, planned.replication_index),
            "random stream derivation mismatch",
        )
        for stream in actual.streams:
            require(
                stream.seed not in seen, "random stream reused across runs/partitions"
            )
            seen.add(stream.seed)
        rows.append(
            dict(
                zip(
                    COLUMNS,
                    (
                        actual.run_id,
                        actual.scenario_id,
                        str(actual.replication_index),
                        planned.partition,
                    ),
                    strict=True,
                )
            )
        )
    return rows


def write_splits(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_splits(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        require(reader.fieldnames == list(COLUMNS), "invalid split headers")
        return list(reader)
