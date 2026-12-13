"""Generate the approved pilot and a temporary repeat; write structural evidence."""

import tempfile
from collections import Counter
from pathlib import Path

from queueless.data.bundle import validate_bundle
from queueless.data.configuration import load_config
from queueless.data.generation import generate
from queueless.data.manifests import ARTIFACTS, file_hash
from queueless.data.serialization import write_json


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    config = load_config(root / "configs/datasets/pilot_v1.json")
    destination = root / "data/synthetic" / config.dataset_id
    first = generate(config, destination)
    validation = validate_bundle(destination)
    with tempfile.TemporaryDirectory(
        prefix=".pilot-repeat-", dir=destination.parent
    ) as tmp:
        repeat_path = Path(tmp) / "bundle"
        repeat = generate(config, repeat_path)
        repeat_validation = validate_bundle(repeat_path)
        equal_files = {
            name: file_hash(destination / name) == file_hash(repeat_path / name)
            for name in ARTIFACTS
        }
        if first["logical_digest"] != repeat["logical_digest"] or not all(
            equal_files.values()
        ):
            raise RuntimeError("Pilot reproducibility verification failed")
    rows = first["record_count"]
    sizes = {name: info["bytes"] for name, info in first["files"].items()}
    evidence = {
        "dataset_id": config.dataset_id,
        "expected_observations": config.expected_observations,
        "actual_observations": rows,
        "runs": len(config.runs),
        "configurations": len(config.scenarios),
        "runs_by_partition": dict(Counter(r.partition for r in config.runs)),
        "master_seed": config.master_seed,
        "logical_digest": first["logical_digest"],
        "observation_digest": first["observation_digest"],
        "source": first["source"],
        "environment": first["environment"],
        "lock_sha256": first["lock_sha256"],
        "files": first["files"],
        "manifest_sha256": file_hash(destination / "manifest.json"),
        "quality": validation["quality"],
        "validation_passed": validation["valid"] and repeat_validation["valid"],
        "repeat_logical_equal": first["logical_digest"] == repeat["logical_digest"],
        "repeat_artifact_byte_equality": equal_files,
        "temporary_repeat_removed": not Path(tmp).exists(),
        "performance": first["performance"],
        "repeat_performance": repeat["performance"],
        "storage_bytes_per_row": {name: size / rows for name, size in sizes.items()},
        "extrapolation_100000_rows": {
            "generation_seconds_linear": first["performance"][
                "total_generation_seconds"
            ]
            * 100000
            / rows,
            "csv_bytes_linear": sizes["observations.csv"] * 100000 / rows,
            "parquet_bytes_linear": sizes["observations.parquet"] * 100000 / rows,
            "assumptions": "Linear row scaling at pilot workload/instrumentation; not measured research performance. Run-count scaling and configuration/row-group overhead may differ. No measured full-dataset RAM estimate.",
        },
    }
    write_json(root / "docs/PILOT_EVIDENCE.json", evidence)
    print(
        f"Pilot: {rows} rows; both validations passed; repeat logical and artifact hashes match"
    )
    print(first["performance"])


if __name__ == "__main__":
    main()
