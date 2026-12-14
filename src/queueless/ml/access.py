"""Filter run IDs in Arrow before constructing any outcome objects."""

from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from queueless.analysis.access import identity
from queueless.analysis.contracts import DATASET, Scope
from queueless.data.parquet_io import observation_schema
from queueless.data.serialization import decode, encode
from queueless.data.splits import read_splits
from queueless.domain import QueueObservation


def permitted_observations(path: Path, allowed: set[str]):
    with pq.ParquetFile(path) as file:
        if not file.schema_arrow.equals(observation_schema(), check_metadata=True):
            raise ValueError("observation schema mismatch")
        for i in range(file.num_row_groups):
            ids = (
                file.read_row_group(i, columns=["run_id"]).column("run_id").to_pylist()
            )
            indices = [j for j, run in enumerate(ids) if run in allowed]
            if not indices:
                continue
            # Shared row groups can require physical reads, but take precedes Python
            # outcome conversion and domain decoding. No protected row is returned.
            selected = file.read_row_group(i).take(indices)
            for row in selected.to_pylist():
                yield decode(QueueObservation, encode(row), "permitted observation")


def load(
    partition: str,
    purpose: str = "Phase 3B frozen development protocol",
    directory: Path = DATASET,
) -> pd.DataFrame:
    Scope(partition, purpose)  # Reject before touching manifest or outcome columns.
    manifest = identity(directory)
    allowed = {
        r["run_id"]
        for r in read_splits(directory / "splits.csv")
        if r["partition"] == partition
    }
    runs = {
        r["metadata"]["run_id"]: r["metadata"]
        for r in manifest["runs"]
        if r["metadata"]["run_id"] in allowed
    }
    rows = []
    for o in permitted_observations(directory / "observations.parquet", allowed):
        metadata = runs[o.run_id]
        start = pd.Timestamp(metadata["simulated_start_time"])
        end = pd.Timestamp(metadata["simulated_end_time"])
        rows.append(
            {
                "observation_id": o.observation_id,
                "run_id": o.run_id,
                "scenario_id": o.scenario_id,
                "arrival_minutes": (o.arrival_time - start).total_seconds() / 60,
                "minute_of_day": o.arrival_time.hour * 60
                + o.arrival_time.minute
                + o.arrival_time.second / 60,
                "potential_followup": (end - o.arrival_time).total_seconds() / 60,
                "run_duration_minutes": (end - start).total_seconds() / 60,
                "wait": o.waiting_time_minutes,
                "service": o.service_duration_minutes,
                "censor_duration": o.waiting_lower_bound_minutes,
                "status": o.outcome_status.value,
                "queue": o.queue_length_at_arrival,
                "active": o.active_counters,
                "busy": o.busy_counters_at_arrival,
            }
        )
    frame = pd.DataFrame(rows).replace({None: np.nan})
    if not set(frame.run_id) <= allowed or frame.observation_id.duplicated().any():
        raise ValueError("partition isolation or identifier failure")
    return frame


def training_runs(directory: Path = DATASET) -> pd.DataFrame:
    manifest = identity(directory)
    allowed = {
        r["run_id"]
        for r in read_splits(directory / "splits.csv")
        if r["partition"] == "train"
    }
    return pd.DataFrame(
        [
            {
                "run_id": r["metadata"]["run_id"],
                "scenario_id": r["metadata"]["scenario_id"],
            }
            for r in manifest["runs"]
            if r["metadata"]["run_id"] in allowed
        ]
    )
