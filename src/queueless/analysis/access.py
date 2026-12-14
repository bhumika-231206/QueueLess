"""Protected scopes; structural receipts never expose test outcome summaries."""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from queueless.analysis.contracts import DATASET, ROOT, Scope
from queueless.data.bundle import validate_bundle
from queueless.data.configuration import GenerationConfig
from queueless.data.manifests import checked_manifest, file_hash
from queueless.data.parquet_io import read_parquet
from queueless.data.serialization import decode, read_json
from queueless.data.splits import read_splits
from queueless.domain.validation import require


def identity(directory: Path = DATASET) -> dict:
    evidence = read_json(ROOT / "docs/RESEARCH_DATASET_EVIDENCE.json")
    require(
        file_hash(directory / "manifest.json") == evidence["manifest_sha256"],
        "frozen manifest mismatch",
    )
    manifest = checked_manifest(directory)
    require(
        manifest["logical_digest"] == evidence["logical_digest"],
        "frozen logical identity mismatch",
    )
    return manifest


def verify(directory: Path = DATASET) -> dict:
    identity(directory)
    result = validate_bundle(directory)
    return {key: result[key] for key in ("valid", "record_count", "logical_digest")}


@dataclass(frozen=True)
class DevelopmentData:
    frame: pd.DataFrame
    scenarios: dict
    scope: Scope
    logical_digest: str


def load(scope: Scope | None = None, directory: Path = DATASET) -> DevelopmentData:
    scope = scope or Scope()
    manifest = identity(directory)
    config = decode(GenerationConfig, manifest["configuration"])
    allowed = {
        r["run_id"]
        for r in read_splits(directory / "splits.csv")
        if r["partition"] == scope.partition
    }
    runs = {
        r["metadata"]["run_id"]: r["metadata"]
        for r in manifest["runs"]
        if r["metadata"]["run_id"] in allowed
    }
    scenarios = {
        s.scenario_id: s
        for s in config.scenarios
        if any(r["scenario_id"] == s.scenario_id for r in runs.values())
    }
    rows = []
    # The trusted iterator decodes records, but only permitted runs are returned or
    # aggregated. The manifest's outcome metrics never enter analysis data.
    for observation in read_parquet(directory / "observations.parquet"):
        if observation.run_id not in allowed:
            continue
        run = runs[observation.run_id]
        start = pd.Timestamp(run["simulated_start_time"])
        end = pd.Timestamp(run["simulated_end_time"])
        rows.append(
            {
                "run_id": observation.run_id,
                "scenario_id": observation.scenario_id,
                "family": scenarios[observation.scenario_id].kind.value,
                "variant": observation.scenario_id.rsplit("-", 1)[1],
                "arrival_minutes": (observation.arrival_time - start).total_seconds()
                / 60,
                "arrival_time": observation.arrival_time,
                "minute_of_day": (
                    observation.arrival_time.hour * 60
                    + observation.arrival_time.minute
                    + observation.arrival_time.second / 60
                ),
                "potential_followup": (end - observation.arrival_time).total_seconds()
                / 60,
                "run_duration_minutes": (end - start).total_seconds() / 60,
                "wait": observation.waiting_time_minutes,
                "service": observation.service_duration_minutes,
                "censor_duration": observation.waiting_lower_bound_minutes,
                "status": observation.outcome_status.value,
                "queue": observation.queue_length_at_arrival,
                "active": observation.active_counters,
                "busy": observation.busy_counters_at_arrival,
            }
        )
    frame = pd.DataFrame(rows)
    require(set(frame.run_id) <= allowed, "partition escaped filter")
    return DevelopmentData(frame, scenarios, scope, manifest["logical_digest"])
