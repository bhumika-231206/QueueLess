"""Verify a protected offline research store before staging frozen CI models.

The store must be provisioned and access-controlled outside the checkout.
The research dataset is hashed but never copied into the test checkout.
"""

import argparse
import json
import shutil
from pathlib import Path

from queueless.analysis.access import identity
from queueless.data.manifests import file_hash

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "configs/deployment/serving_artifacts_v1.json"
DESTINATION = ROOT / "artifacts/ml"


def _protocol_path() -> Path:
    return ROOT / "configs/evaluation/phase3d_v1.json"


def prepare(trusted_root: Path) -> dict[str, object]:
    """Copy only the eight pinned files after verifying source and dataset."""
    if not trusted_root.is_absolute() or trusted_root.is_symlink():
        raise ValueError("trusted root must be an absolute, nonsymlink path")
    source_root = trusted_root.resolve(strict=True)
    if source_root.is_relative_to(ROOT.resolve()):
        raise ValueError("trusted input store must be outside the checkout")
    if DESTINATION.exists() or DESTINATION.is_symlink():
        raise FileExistsError("CI artifact destination must start absent")
    if not DESTINATION.resolve(strict=False).is_relative_to(ROOT.resolve()):
        raise ValueError("CI artifact destination escapes checkout")

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    if manifest["version"] != "serving-artifacts-v1":
        raise ValueError("unsupported trusted model manifest")
    protocol = _protocol_path()
    if file_hash(protocol) != manifest["phase3d_protocol_sha256"]:
        raise ValueError("frozen protocol checksum mismatch")
    model_root = source_root / "artifacts/ml"
    files = manifest["files_sha256"]
    verified: list[tuple[Path, str]] = []
    for relative, expected in files.items():
        path = model_root / relative
        if (
            path.is_symlink()
            or not path.is_file()
            or not path.resolve(strict=True).is_relative_to(
                model_root.resolve(strict=True)
            )
            or file_hash(path) != expected
        ):
            raise ValueError(f"missing, unsafe or mismatched trusted file: {relative}")
        verified.append((path, relative))

    dataset = source_root / "data/synthetic/queueless-research-v1"
    if not dataset.is_dir() or dataset.is_symlink():
        raise FileNotFoundError("frozen research dataset missing from trusted store")
    dataset_manifest = identity(dataset)

    for path, relative in verified:
        target = DESTINATION / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        if file_hash(target) != files[relative]:
            raise ValueError("staged model checksum mismatch")
    return {
        "serving_files": len(files),
        "dataset_logical_digest": dataset_manifest["logical_digest"],
        "protocol_sha256": manifest["phase3d_protocol_sha256"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trusted-root", type=Path, required=True)
    arguments = parser.parse_args()
    print(json.dumps(prepare(arguments.trusted_root), sort_keys=True))


if __name__ == "__main__":
    main()
