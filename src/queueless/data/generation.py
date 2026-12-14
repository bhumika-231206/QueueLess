"""Generate approved fixed schedules with atomic publication and stage timings."""

import hashlib
import tempfile
import tracemalloc
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

import pyarrow as pa

from queueless.data.bundle import scan_observations, validate_bundle
from queueless.data.configuration import GenerationConfig, design_signature, load_config
from queueless.data.csv_io import ObservationCSVWriter
from queueless.data.manifests import (
    ARTIFACTS,
    environment,
    file_hash,
    logical_identity,
    save_manifest,
    source_inventory,
)
from queueless.data.parquet_io import ObservationParquetWriter
from queueless.data.quality import markdown
from queueless.data.serialization import canonical, encode, write_json
from queueless.data.splits import assignment_rows, write_splits
from queueless.domain import DatasetProvenance, SourceType
from queueless.domain.validation import require
from queueless.simulation import simulate


def authorize_config(config: GenerationConfig) -> None:
    if config.profile == "pilot":
        require(
            len(config.runs) <= 40 and config.expected_observations <= 5000,
            "pilot exceeds approved run/expected-row budget",
        )
    else:
        approved = load_config(
            Path(__file__).resolve().parents[3] / "configs/datasets/research_v1.json"
        )
        require(
            canonical(config) == canonical(approved),
            "research generation requires the exact approved research_v1 schedule",
        )


def generate(config: GenerationConfig, destination: Path) -> dict:
    authorize_config(config)
    require(not destination.exists(), "refusing to overwrite an existing dataset")
    destination.parent.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    require(
        not tracemalloc.is_tracing(),
        "generation requires its own memory measurement scope",
    )
    tracemalloc.start()
    try:
        with tempfile.TemporaryDirectory(
            prefix=".dataset-stage-", dir=destination.parent
        ) as temporary:
            staging = Path(temporary)
            bundle = staging / "bundle"
            bundle.mkdir()
            source = source_inventory()
            timers = {
                "simulation_seconds": 0.0,
                "csv_serialization_seconds": 0.0,
                "parquet_serialization_seconds": 0.0,
            }
            runs, metrics = [], []
            scenarios = {s.scenario_id: s for s in config.scenarios}
            writer = ObservationCSVWriter(bundle / "observations.csv")
            parquet = ObservationParquetWriter(bundle / "observations.parquet")
            expected_hash = hashlib.sha256()
            try:
                for index, assignment in enumerate(config.runs, start=1):
                    tick = perf_counter()
                    result = simulate(
                        scenarios[assignment.scenario_id],
                        master_seed=config.master_seed,
                        replication_index=assignment.replication_index,
                        origin=config.origin,
                        retain_events=False,
                    )
                    timers["simulation_seconds"] += perf_counter() - tick
                    runs.append(result.run)
                    metrics.append(asdict(result.metrics))
                    for row in result.observations:
                        expected_hash.update(canonical(row) + b"\n")
                    tick = perf_counter()
                    writer.write(result.observations)
                    timers["csv_serialization_seconds"] += perf_counter() - tick
                    tick = perf_counter()
                    parquet.write(result.observations)
                    timers["parquet_serialization_seconds"] += perf_counter() - tick
                    del result
                    if config.profile == "research" and index % 25 == 0:
                        print(
                            f"research generation: {index}/{len(config.runs)} runs complete",
                            flush=True,
                        )
            finally:
                tick = perf_counter()
                writer.close()
                timers["csv_serialization_seconds"] += perf_counter() - tick
                tick = perf_counter()
                parquet.close()
                timers["parquet_serialization_seconds"] += perf_counter() - tick
            provenance = DatasetProvenance(
                dataset_id=config.dataset_id,
                source_type=SourceType.SYNTHETIC,
                created_at=datetime.now(UTC),
                method=f"QueueSim fixed-schedule {config.profile} generation",
                privacy_note="Synthetic anonymous events; not measured cafeteria behavior",
                run_ids=tuple(r.run_id for r in runs),
            )
            write_splits(bundle / "splits.csv", assignment_rows(config, tuple(runs)))
            tick = perf_counter()
            quality, observation_digest = scan_observations(
                bundle, config, tuple(runs), provenance, metrics
            )
            timers["import_validation_seconds"] = perf_counter() - tick
            require(
                observation_digest == expected_hash.hexdigest(),
                "export/import differs from original observations",
            )
            write_json(bundle / "quality.json", quality)
            (bundle / "quality.md").write_text(
                markdown(quality), encoding="utf-8", newline="\n"
            )
            root = Path(__file__).resolve().parents[3]
            tick = perf_counter()
            files = {
                name: {
                    "sha256": file_hash(bundle / name),
                    "bytes": (bundle / name).stat().st_size,
                }
                for name in ARTIFACTS
            }
            timers["checksum_seconds"] = perf_counter() - tick
            require(
                source["digest"] == source_inventory()["digest"],
                "source changed during dataset generation",
            )
            _, peak = tracemalloc.get_traced_memory()
            timers.update(
                total_generation_seconds=perf_counter() - started,
                python_peak_bytes=peak,
                arrow_pool_peak_bytes=pa.default_memory_pool().max_memory(),
                memory_limitations="tracemalloc excludes many native allocations; Arrow pool peak is process-lifetime, not total RSS; timings include tracemalloc overhead",
            )
            manifest = {
                "version": "1.0.0",
                "observation_schema": "1.0.0",
                "configuration": encode(config),
                "configuration_fingerprints": {
                    s.scenario_id: s.configuration_fingerprint()
                    for s in config.scenarios
                },
                "design_signatures": {
                    s.scenario_id: design_signature(s) for s in config.scenarios
                },
                "runs": [
                    {"metadata": encode(run), "metrics": m}
                    for run, m in zip(runs, metrics, strict=True)
                ],
                "provenance": encode(provenance),
                "expected_observations": config.expected_observations,
                "record_count": quality["totals"]["observations"],
                "observation_digest": observation_digest,
                "logical_digest": "",
                "environment": environment(),
                "source": source,
                "lock_sha256": file_hash(root / "requirements/windows-py312.lock"),
                "files": files,
                "performance": timers,
                "limitations": [
                    "Entirely synthetic, not measured cafeteria behavior",
                    "No abandonment simulation",
                    "Known waits exclude still-waiting targets; all observations retained",
                    "Reproducibility tested only in pinned Windows/Python environment",
                ],
            }
            manifest["logical_digest"] = logical_identity(manifest)
            save_manifest(bundle, manifest)
            tick = perf_counter()
            validate_bundle(bundle)
            timers["final_integrity_validation_seconds"] = perf_counter() - tick
            timers["total_generation_seconds"] = perf_counter() - started
            timers["python_peak_bytes"] = tracemalloc.get_traced_memory()[1]
            save_manifest(bundle, manifest)
            # Rename only a new, fully validated bundle; never replace existing data.
            require(not destination.exists(), "destination appeared during generation")
            bundle.rename(destination)
            return manifest
    finally:
        tracemalloc.stop()
