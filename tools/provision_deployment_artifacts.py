"""Stage and verify the eight frozen files needed for trusted local inference.

The manifest is tracked. The source and destination are fixed workspace paths;
no archive is extracted, model is deserialized, or remote file is downloaded.
"""

import argparse
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "artifacts/ml"
DESTINATION = ROOT / "artifacts/deployment/phase6a_v1"
MANIFEST = ROOT / "configs/deployment/serving_artifacts_v1.json"
PROTOCOL = ROOT / "configs/evaluation/phase3d_v1.json"


def _digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(chunk)
    return value.hexdigest()


def _check_file(base: Path, relative: str, expected: str) -> None:
    target = (base / relative).resolve(strict=True)
    if not target.is_relative_to(base.resolve(strict=True)) or not target.is_file():
        raise ValueError(f"unsafe artifact path: {relative}")
    if _digest(target) != expected:
        raise ValueError(f"frozen artifact hash mismatch: {relative}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("stage", "verify"))
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if manifest["version"] != "serving-artifacts-v1":
        raise ValueError("unsupported deployment artifact manifest")
    if _digest(PROTOCOL) != manifest["phase3d_protocol_sha256"]:
        raise ValueError("frozen Phase 3D protocol hash mismatch")
    files = manifest["files_sha256"]
    if args.command == "stage":
        if DESTINATION.exists() or DESTINATION.is_symlink():
            raise FileExistsError(
                "deployment artifact directory already exists; verify it"
            )
        for relative, expected in files.items():
            _check_file(SOURCE, relative, expected)
        DESTINATION.mkdir(parents=True)
        for relative in files:
            target = DESTINATION / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOURCE / relative, target)
    for relative, expected in files.items():
        _check_file(DESTINATION, relative, expected)
    found = {
        path.relative_to(DESTINATION).as_posix()
        for path in DESTINATION.rglob("*")
        if path.is_file()
    }
    if found != set(files):
        raise ValueError("deployment artifact bundle has missing or extra files")
    print(f"Verified {len(files)} trusted serving files and frozen protocol")


if __name__ == "__main__":
    main()
