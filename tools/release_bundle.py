"""Create or verify a local, hash-pinned serving archive without deserializing it.

Only the tracked serving manifest is authoritative. The ZIP is an offline
transport format, not a source of trust or an automatic download mechanism.
"""

import argparse
import hashlib
import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "configs/deployment/serving_artifacts_v1.json"
PROTOCOL = ROOT / "configs/evaluation/phase3d_v1.json"
SOURCE = ROOT / "artifacts/ml"
DEFAULT_ARCHIVE = ROOT / "artifacts/deployment/release/queueless-serving-v1.zip"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _manifest() -> dict:
    manifest = json.loads(MANIFEST.read_bytes())
    if manifest["version"] != "serving-artifacts-v1":
        raise ValueError("unsupported serving manifest")
    if digest(PROTOCOL.read_bytes()) != manifest["phase3d_protocol_sha256"]:
        raise ValueError("frozen protocol hash mismatch")
    return manifest


def _payload(source: Path, relative: str, expected: str) -> bytes:
    path = source / relative
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"missing or unsafe trusted file: {relative}")
    if not path.resolve().is_relative_to(source.resolve()):
        raise ValueError(f"unsafe trusted file: {relative}")
    data = path.read_bytes()
    if digest(data) != expected:
        raise ValueError(f"trusted file hash mismatch: {relative}")
    return data


def _release_metadata(files: dict[str, bytes], manifest: dict) -> bytes:
    return (
        json.dumps(
            {
                "release_version": "queueless-serving-v1",
                "protocol_sha256": manifest["phase3d_protocol_sha256"],
                "compatibility": "Python 3.12; Windows x64 and Linux x86_64 serving verified locally; exact dependency locks required",
                "files": {
                    name: {"bytes": len(data), "sha256": digest(data)}
                    for name, data in sorted(files.items())
                },
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        + "\n"
    ).encode()


def create(archive: Path, source: Path = SOURCE) -> dict:
    """Build a deterministic ZIP from exactly the eight pinned serving files."""
    manifest = _manifest()
    files = {
        relative: _payload(source, relative, expected)
        for relative, expected in manifest["files_sha256"].items()
    }
    if archive.exists():
        raise FileExistsError("release archive already exists")
    archive.parent.mkdir(parents=True, exist_ok=True)
    entries = {"release.json": _release_metadata(files, manifest)}
    entries.update({f"artifacts/ml/{name}": data for name, data in files.items()})
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as output:
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            output.writestr(info, data)
    return verify(archive)


def verify(archive: Path) -> dict:
    """Reject extra, unsafe, duplicate, oversized or hash-mismatched entries."""
    manifest = _manifest()
    expected = {f"artifacts/ml/{name}" for name in manifest["files_sha256"]}
    expected.add("release.json")
    with zipfile.ZipFile(archive) as bundle:
        infos = bundle.infolist()
        names = [info.filename for info in infos]
        if len(names) != len(expected) or set(names) != expected:
            raise ValueError("unexpected, duplicate or missing archive entries")
        if any(
            info.is_dir()
            or info.file_size > 128 * 1024 * 1024
            or info.flag_bits & 1
            or info.filename.startswith("/")
            or "\\" in info.filename
            or ".." in Path(info.filename).parts
            or (info.external_attr >> 16) & 0o170000 == 0o120000
            for info in infos
        ):
            raise ValueError("unsafe archive entry")
        files = {
            name: bundle.read(f"artifacts/ml/{name}")
            for name in manifest["files_sha256"]
        }
        for name, data in files.items():
            if digest(data) != manifest["files_sha256"][name]:
                raise ValueError(f"archive hash mismatch: {name}")
        if bundle.read("release.json") != _release_metadata(files, manifest):
            raise ValueError("release metadata mismatch")
    return {
        "version": "queueless-serving-v1",
        "archive_bytes": archive.stat().st_size,
        "archive_sha256": digest(archive.read_bytes()),
        "files": {
            name: {"bytes": len(data), "sha256": digest(data)}
            for name, data in sorted(files.items())
        },
    }


def provision(archive: Path, destination: Path) -> dict:
    """Stage verified bytes to a new directory, never over existing data."""
    receipt = verify(archive)
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("destination already exists")
    destination.mkdir(parents=True)
    try:
        with zipfile.ZipFile(archive) as bundle:
            for relative, metadata in receipt["files"].items():
                target = destination / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                with bundle.open(f"artifacts/ml/{relative}") as source:
                    with target.open("xb") as output:
                        shutil.copyfileobj(source, output)
                if digest(target.read_bytes()) != metadata["sha256"]:
                    raise ValueError(f"staged hash mismatch: {relative}")
    except Exception:
        shutil.rmtree(destination)
        raise
    return receipt


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("create", "verify", "provision"))
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--destination", type=Path)
    args = parser.parse_args()
    if args.command == "create":
        receipt = create(args.archive)
    elif args.command == "verify":
        receipt = verify(args.archive)
    else:
        if args.destination is None:
            parser.error("provision requires --destination")
        receipt = provision(args.archive, args.destination)
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    main()
