"""The trusted CI handoff verifies bytes before any model deserialization."""

import hashlib
import json
from pathlib import Path

import pytest

from tools import prepare_trusted_ci as ci


def _sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _fixture(tmp_path: Path, monkeypatch):
    checkout = tmp_path / "checkout"
    trusted = tmp_path / "trusted"
    checkout.mkdir()
    model = trusted / "artifacts/ml/model.joblib"
    model.parent.mkdir(parents=True)
    model.write_bytes(b"controlled model bytes; never deserialized")
    dataset = trusted / "data/synthetic/queueless-research-v1"
    dataset.mkdir(parents=True)
    protocol = checkout / "protocol.json"
    protocol.write_bytes(b"controlled protocol")
    manifest = checkout / "serving.json"
    manifest.write_text(
        json.dumps(
            {
                "version": "serving-artifacts-v1",
                "phase3d_protocol_sha256": _sha(protocol.read_bytes()),
                "files_sha256": {"model.joblib": _sha(model.read_bytes())},
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(ci, "ROOT", checkout)
    monkeypatch.setattr(ci, "MANIFEST", manifest)
    monkeypatch.setattr(ci, "DESTINATION", checkout / "artifacts/ml")
    monkeypatch.setattr(ci, "identity", lambda _: {"logical_digest": "fixture"})
    monkeypatch.setattr(ci, "file_hash", lambda path: _sha(path.read_bytes()))
    monkeypatch.setattr(ci, "_protocol_path", lambda: protocol)
    return trusted, model


def test_stages_only_verified_bytes(monkeypatch, tmp_path):
    trusted, model = _fixture(tmp_path, monkeypatch)
    receipt = ci.prepare(trusted)
    assert receipt["serving_files"] == 1
    assert (ci.DESTINATION / "model.joblib").read_bytes() == model.read_bytes()
    with pytest.raises(FileExistsError):
        ci.prepare(trusted)


def test_rejects_tampered_or_missing_trust_store(monkeypatch, tmp_path):
    trusted, model = _fixture(tmp_path, monkeypatch)
    model.write_bytes(b"tampered")
    with pytest.raises(ValueError, match="mismatched trusted file"):
        ci.prepare(trusted)
    assert not ci.DESTINATION.exists()
    model.unlink()
    with pytest.raises(ValueError, match="missing, unsafe"):
        ci.prepare(trusted)


def test_rejects_relative_trust_root(monkeypatch, tmp_path):
    _fixture(tmp_path, monkeypatch)
    with pytest.raises(ValueError, match="absolute"):
        ci.prepare(Path("relative"))
