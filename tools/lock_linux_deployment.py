"""Record exact hashes of resolved Linux serving wheels in a pip lock file."""

import hashlib
import platform
import sys
from email.parser import BytesParser
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
WHEELS = ROOT / "artifacts/deployment/linux_wheels"
LOCK = ROOT / "requirements/linux-py312.lock"


def main() -> None:
    if sys.platform != "linux" or platform.machine() != "x86_64":
        raise RuntimeError("Linux x86-64 is required to generate this wheel lock")
    if sys.version_info[:2] != (3, 12):
        raise RuntimeError("Python 3.12 is required to generate this wheel lock")
    entries: dict[str, tuple[str, str]] = {}
    for wheel in sorted(WHEELS.glob("*.whl")):
        with ZipFile(wheel) as archive:
            metadata_path = next(
                name
                for name in archive.namelist()
                if name.endswith(".dist-info/METADATA")
            )
            metadata = BytesParser().parsebytes(archive.read(metadata_path))
        name = metadata["Name"].lower().replace("_", "-").replace(".", "-")
        if name in entries:
            raise ValueError(f"duplicate Linux distribution: {name}")
        entries[name] = (
            metadata["Version"],
            hashlib.sha256(wheel.read_bytes()).hexdigest(),
        )
    if not entries:
        raise ValueError("no Linux wheels downloaded")
    lines = [
        "# Linux x86-64 / CPython 3.12 serving wheels only.",
        "# Generated from resolved wheels in the pinned Linux build environment.",
    ]
    lines.extend(
        f"{name}=={version} --hash=sha256:{digest}"
        for name, (version, digest) in sorted(entries.items())
    )
    LOCK.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Locked {len(entries)} Linux serving wheels")


if __name__ == "__main__":
    main()
