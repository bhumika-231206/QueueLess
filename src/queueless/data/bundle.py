"""Streaming CSV/Parquet equality checks and per-run domain validation."""

import hashlib
from itertools import groupby, zip_longest
from pathlib import Path

from queueless.data.configuration import GenerationConfig, design_signature
from queueless.data.csv_io import read_csv
from queueless.data.manifests import checked_manifest, logical_identity
from queueless.data.parquet_io import read_parquet
from queueless.data.quality import QualityAccumulator, empty_counts, markdown
from queueless.data.serialization import canonical, decode, read_json
from queueless.data.splits import assignment_rows, read_splits
from queueless.data.validation import validate_dataset
from queueless.domain import DatasetProvenance, SimulationRunMetadata
from queueless.domain.validation import require


def scan_observations(
    directory: Path,
    config: GenerationConfig,
    runs: tuple[SimulationRunMetadata, ...],
    provenance: DatasetProvenance,
    run_metrics: list[dict],
) -> tuple[dict, str]:
    planned_rows = assignment_rows(config, runs)
    require(
        read_splits(directory / "splits.csv") == planned_rows,
        "split file disagrees with fixed schedule",
    )
    scenarios = {s.scenario_id: s for s in config.scenarios}
    locations = {s.location.location_id: s.location for s in config.scenarios}
    validate_dataset(
        (),
        provenance=provenance,
        locations=tuple(locations.values()),
        scenarios=config.scenarios,
        runs=runs,
    )
    require(len(run_metrics) == len(runs), "run metrics missing")
    run_map = {
        r.run_id: (r, planned_rows[i]["partition"], run_metrics[i])
        for i, r in enumerate(runs)
    }
    seen_ids, seen_runs = set(), set()
    quality = QualityAccumulator()
    for scenario in config.scenarios:
        quality.result["by_configuration"][scenario.scenario_id] = empty_counts()
        quality.result["by_family"].setdefault(scenario.kind.value, empty_counts())
    for assignment in config.runs:
        quality.result["by_partition"].setdefault(assignment.partition, empty_counts())
    digest = hashlib.sha256()

    def pairs():
        for csv_row, parquet_row in zip_longest(
            read_csv(directory / "observations.csv"),
            read_parquet(directory / "observations.parquet"),
        ):
            require(
                csv_row is not None and csv_row == parquet_row,
                "CSV/Parquet round-trip mismatch",
            )
            require(
                csv_row.observation_id not in seen_ids,
                "duplicate observation identifier",
            )
            seen_ids.add(csv_row.observation_id)
            digest.update(canonical(csv_row) + b"\n")
            yield csv_row

    schedule_order = {r.run_id: i for i, r in enumerate(runs)}
    previous = -1
    for run_id, group in groupby(pairs(), key=lambda row: row.run_id):
        require(
            run_id in run_map and run_id not in seen_runs,
            "unknown or noncontiguous run",
        )
        require(
            schedule_order[run_id] > previous,
            "observation run order differs from schedule",
        )
        previous = schedule_order[run_id]
        seen_runs.add(run_id)
        run, partition, metrics = run_map[run_id]
        rows = tuple(group)
        scenario = scenarios[run.scenario_id]
        local_provenance = DatasetProvenance(
            dataset_id=provenance.dataset_id,
            source_type=provenance.source_type,
            created_at=provenance.created_at,
            method=provenance.method,
            privacy_note=provenance.privacy_note,
            run_ids=(run_id,),
        )
        validate_dataset(
            rows,
            provenance=local_provenance,
            locations=(scenario.location,),
            scenarios=(scenario,),
            runs=(run,),
        )
        completed = sum(row.service_end_time is not None for row in rows)
        require(
            metrics["total_arrivals"] == len(rows)
            and metrics["completed_customers"] == completed
            and metrics["unfinished_customers"] == len(rows) - completed,
            "customer conservation/count mismatch",
        )
        for row in rows:
            quality.add(row, scenario.kind.value, partition)
    for run_id, (_, _, metrics) in run_map.items():
        if run_id not in seen_runs:
            require(
                metrics["total_arrivals"]
                == metrics["completed_customers"]
                == metrics["unfinished_customers"]
                == 0,
                "missing nonempty run",
            )
    return quality.result, digest.hexdigest()


def validate_bundle(directory: Path) -> dict:
    manifest = checked_manifest(directory)
    config = decode(GenerationConfig, manifest["configuration"])
    runs = tuple(decode(SimulationRunMetadata, r["metadata"]) for r in manifest["runs"])
    provenance = decode(DatasetProvenance, manifest["provenance"])
    require(provenance.dataset_id == config.dataset_id, "dataset ID mismatch")
    expected_fp = {
        s.scenario_id: s.configuration_fingerprint() for s in config.scenarios
    }
    require(
        manifest["configuration_fingerprints"] == expected_fp,
        "scenario fingerprints mismatch",
    )
    require(
        manifest["design_signatures"]
        == {s.scenario_id: design_signature(s) for s in config.scenarios},
        "design signatures mismatch",
    )
    quality, logical = scan_observations(
        directory, config, runs, provenance, [r["metrics"] for r in manifest["runs"]]
    )
    require(quality == read_json(directory / "quality.json"), "quality report mismatch")
    require(
        (directory / "quality.md").read_text(encoding="utf-8") == markdown(quality),
        "quality markdown mismatch",
    )
    require(
        manifest["record_count"] == quality["totals"]["observations"],
        "manifest record count mismatch",
    )
    require(
        manifest["expected_observations"] == config.expected_observations,
        "expected count mismatch",
    )
    require(
        manifest["observation_digest"] == logical, "logical observation digest mismatch"
    )
    require(
        manifest["logical_digest"] == logical_identity(manifest),
        "dataset logical digest mismatch",
    )
    return {
        "valid": True,
        "record_count": manifest["record_count"],
        "logical_digest": manifest["logical_digest"],
        "quality": quality,
    }
