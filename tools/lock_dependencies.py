"""Create an exact hash lock from downloaded wheels; no network or package installs."""

import hashlib
from email.parser import BytesParser
from pathlib import Path
from zipfile import ZipFile


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    entries: dict[str, tuple[str, str]] = {}
    for wheel in sorted((root / ".dependency_wheels").glob("*.whl")):
        with ZipFile(wheel) as archive:
            metadata_path = next(
                name
                for name in archive.namelist()
                if name.endswith(".dist-info/METADATA")
            )
            metadata = BytesParser().parsebytes(archive.read(metadata_path))
        name = metadata["Name"].lower().replace("_", "-")
        if name in entries:
            raise ValueError(f"Duplicate distribution in wheel cache: {name}")
        entries[name] = (
            metadata["Version"],
            hashlib.sha256(wheel.read_bytes()).hexdigest(),
        )
    if not entries:
        raise ValueError("Download pinned Windows/Python 3.12 wheels first")
    destination = root / "requirements" / "windows-py312.lock"
    destination.parent.mkdir(exist_ok=True)
    lines = [
        "# Windows x86-64 / CPython 3.12 only. Generated from actual downloaded wheels.",
        "# Includes runtime, test/lint, installer and editable-build tooling.",
        "# Local queueless is installed separately with --no-deps --no-build-isolation.",
    ]
    lines.extend(
        f"{name}=={version} --hash=sha256:{digest}"
        for name, (version, digest) in sorted(entries.items())
    )
    destination.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Locked {len(entries)} downloaded distributions: {destination}")


if __name__ == "__main__":
    main()
