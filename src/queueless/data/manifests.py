"""Bundle integrity, environment inventories, and deterministic logical identity."""

import hashlib
import importlib.metadata
import platform
import subprocess
from pathlib import Path

from queueless.data.serialization import canonical, read_json, write_json
from queueless.domain.validation import require

ARTIFACTS = (
    "observations.csv",
    "observations.parquet",
    "splits.csv",
    "quality.json",
    "quality.md",
)
MANIFEST_KEYS = {
    "version",
    "observation_schema",
    "configuration",
    "configuration_fingerprints",
    "design_signatures",
    "runs",
    "provenance",
    "expected_observations",
    "record_count",
    "observation_digest",
    "logical_digest",
    "environment",
    "source",
    "lock_sha256",
    "files",
    "performance",
    "limitations",
}


def file_hash(path: Path) -> str:
    result = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def source_inventory() -> dict:
    root = Path(__file__).resolve().parents[3]
    paths = sorted([*root.joinpath("src").rglob("*.py"), root / "pyproject.toml"])
    files = {p.relative_to(root).as_posix(): file_hash(p) for p in paths}
    try:
        revision = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True
        ).strip()
        dirty = bool(
            subprocess.check_output(
                ["git", "status", "--porcelain"], cwd=root, text=True
            ).strip()
        )
    except (OSError, subprocess.CalledProcessError):
        revision, dirty = "unavailable", True
    return {
        "revision": revision,
        "dirty": dirty,
        "files": files,
        "digest": hashlib.sha256(canonical(files)).hexdigest(),
    }


def environment() -> dict:
    return {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "dependencies": dict(
            sorted(
                (d.metadata["Name"].lower(), d.version)
                for d in importlib.metadata.distributions()
            )
        ),
    }


def save_manifest(directory: Path, manifest: dict) -> None:
    write_json(directory / "manifest.json", manifest)
    (directory / "manifest.sha256").write_text(
        file_hash(directory / "manifest.json") + "\n", encoding="ascii"
    )


def checked_manifest(directory: Path) -> dict:
    require(not directory.is_symlink(), "dataset directory cannot be a symlink")
    manifest_path = directory / "manifest.json"
    for name in (*ARTIFACTS, "manifest.json", "manifest.sha256"):
        path = directory / name
        require(
            path.is_file()
            and not path.is_symlink()
            and path.resolve().parent == directory.resolve(),
            f"missing/unsafe dataset file: {name}",
        )
    require(
        (directory / "manifest.sha256").read_text(encoding="ascii").strip()
        == file_hash(manifest_path),
        "manifest checksum mismatch",
    )
    value = read_json(manifest_path)
    require(set(value) == MANIFEST_KEYS, "manifest field mismatch")
    require(
        set(value["source"]) == {"revision", "dirty", "files", "digest"},
        "source metadata incomplete",
    )
    require(
        value["source"]["digest"]
        == hashlib.sha256(canonical(value["source"]["files"])).hexdigest(),
        "source inventory digest mismatch",
    )
    require(
        set(value["environment"]) == {"python", "platform", "dependencies"},
        "environment metadata incomplete",
    )
    require(
        {"queueless", "numpy", "simpy", "pyarrow"}
        <= set(value["environment"]["dependencies"]),
        "dependency provenance incomplete",
    )
    for run in value["runs"]:
        require(set(run) == {"metadata", "metrics"}, "run entry fields mismatch")
    require(
        value["version"] == "1.0.0" and value["observation_schema"] == "1.0.0",
        "unsupported manifest/schema version",
    )
    require(
        set(value["files"]) == set(ARTIFACTS), "manifest artifact references mismatch"
    )
    for name, info in value["files"].items():
        require(set(info) == {"sha256", "bytes"}, "invalid file metadata")
        require(
            info["sha256"] == file_hash(directory / name)
            and info["bytes"] == (directory / name).stat().st_size,
            f"file checksum/size mismatch: {name}",
        )
    return value


def logical_identity(manifest: dict) -> str:
    core = {
        key: manifest[key]
        for key in (
            "configuration",
            "observation_digest",
            "configuration_fingerprints",
            "design_signatures",
            "lock_sha256",
        )
    }
    core["source_digest"] = manifest["source"]["digest"]
    core["dependencies"] = manifest["environment"]["dependencies"]
    core["format"] = "queueless-dataset-logical-v1"
    return hashlib.sha256(canonical(core)).hexdigest()
