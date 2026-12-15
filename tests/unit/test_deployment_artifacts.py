"""Security checks for deployment artifact paths and pinned bytes."""

import hashlib

import pytest

from tools.provision_deployment_artifacts import _check_file


def test_artifact_check_accepts_only_expected_bytes(tmp_path):
    artifact = tmp_path / "model.joblib"
    artifact.write_bytes(b"controlled test fixture")
    expected = hashlib.sha256(artifact.read_bytes()).hexdigest()
    _check_file(tmp_path, artifact.name, expected)
    artifact.write_bytes(b"tampered fixture")
    with pytest.raises(ValueError, match="hash mismatch"):
        _check_file(tmp_path, artifact.name, expected)


def test_artifact_check_rejects_path_outside_bundle(tmp_path):
    root = tmp_path / "bundle"
    root.mkdir()
    outside = tmp_path / "outside.joblib"
    outside.write_bytes(b"controlled test fixture")
    expected = hashlib.sha256(outside.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="unsafe artifact path"):
        _check_file(root, "../outside.joblib", expected)
