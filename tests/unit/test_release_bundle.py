"""Trusted release transport is allowlisted and verified before staging."""

import zipfile

import pytest

from queueless.data.manifests import file_hash
from tools import release_bundle as bundle


def test_release_round_trip_and_reject_existing_destination(tmp_path, monkeypatch):
    source = tmp_path / "source"
    source.mkdir()
    payload = source / "model.joblib"
    payload.write_bytes(b"controlled frozen fixture, never deserialized")
    monkeypatch.setattr(
        bundle,
        "_manifest",
        lambda: {
            "phase3d_protocol_sha256": "fixture",
            "files_sha256": {"model.joblib": file_hash(payload)},
        },
    )
    archive = tmp_path / "bundle.zip"
    created = bundle.create(archive, source)
    assert created == bundle.verify(archive)
    destination = tmp_path / "staged"
    assert bundle.provision(archive, destination) == created
    assert (destination / "model.joblib").read_bytes() == payload.read_bytes()
    with pytest.raises(FileExistsError):
        bundle.provision(archive, destination)


@pytest.mark.parametrize("unsafe", ["../escape", "artifacts/ml/extra", "/absolute"])
def test_release_rejects_unexpected_or_unsafe_entries(tmp_path, monkeypatch, unsafe):
    source = tmp_path / "source"
    source.mkdir()
    payload = source / "model.joblib"
    payload.write_bytes(b"fixture")
    monkeypatch.setattr(
        bundle,
        "_manifest",
        lambda: {
            "phase3d_protocol_sha256": "fixture",
            "files_sha256": {"model.joblib": file_hash(payload)},
        },
    )
    archive = tmp_path / "bundle.zip"
    bundle.create(archive, source)
    with zipfile.ZipFile(archive, "a") as modified:
        modified.writestr(unsafe, b"unsafe")
    with pytest.raises(ValueError, match="unexpected"):
        bundle.verify(archive)


def test_release_rejects_corrupt_pinned_bytes(tmp_path, monkeypatch):
    source = tmp_path / "source"
    source.mkdir()
    payload = source / "model.joblib"
    payload.write_bytes(b"fixture")
    monkeypatch.setattr(
        bundle,
        "_manifest",
        lambda: {
            "phase3d_protocol_sha256": "fixture",
            "files_sha256": {"model.joblib": file_hash(payload)},
        },
    )
    archive = tmp_path / "bundle.zip"
    bundle.create(archive, source)
    with zipfile.ZipFile(archive, "a") as modified:
        modified.writestr("artifacts/ml/model.joblib", b"tampered")
    with pytest.raises(ValueError, match="duplicate"):
        bundle.verify(archive)


def test_release_rejects_corrupt_source_before_archive_creation(tmp_path, monkeypatch):
    source = tmp_path / "source"
    source.mkdir()
    payload = source / "model.joblib"
    payload.write_bytes(b"trusted fixture")
    expected = file_hash(payload)
    payload.write_bytes(b"corrupt fixture")
    monkeypatch.setattr(
        bundle,
        "_manifest",
        lambda: {
            "phase3d_protocol_sha256": "fixture",
            "files_sha256": {"model.joblib": expected},
        },
    )
    archive = tmp_path / "bundle.zip"
    with pytest.raises(ValueError, match="hash mismatch"):
        bundle.create(archive, source)
    assert not archive.exists()
