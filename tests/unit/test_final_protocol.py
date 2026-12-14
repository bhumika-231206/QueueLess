"""Controlled-fixture checks; never open protected test outcomes."""

from pathlib import Path

import pytest

from queueless.analysis.contracts import Scope
from queueless.evaluation import final


def test_frozen_protocol_and_candidates():
    cfg = final.frozen_config()
    assert cfg["preselected_point_candidate"] == "xgboost"
    assert cfg["primary_pair"] == ["xgboost", "queue_state"]
    assert cfg["practical_improvement_minutes"] == 0.05
    assert set(cfg["candidate_artifact_sha256"]) == set(final.ARTIFACTS)


def test_protected_access_rejected_before_identity(monkeypatch):
    def forbidden(*_args, **_kwargs):
        raise AssertionError("identity touched before authorization")

    monkeypatch.setattr(final, "verify_identities", forbidden)
    with pytest.raises(ValueError, match="authorization"):
        final.protected_frame(
            "id_test", authorized=False, cfg={}, directory=Path("absent")
        )
    with pytest.raises(ValueError, match="authorization"):
        final.protected_frame(
            "train", authorized=True, cfg={}, directory=Path("absent")
        )
    with pytest.raises(ValueError, match="authorization"):
        final.evaluate("ood_test", authorized=False, output=Path("absent"))


def test_hash_failure_precedes_outcome_decoder(monkeypatch, tmp_path):
    monkeypatch.setattr(
        final, "identity", lambda _directory: {"logical_digest": "expected"}
    )
    monkeypatch.setattr(final, "file_hash", lambda _path: "tampered")
    monkeypatch.setattr(
        final,
        "permitted_observations",
        lambda *_: (_ for _ in ()).throw(AssertionError("decoded outcomes")),
    )
    cfg = {
        "dataset_logical_digest": "expected",
        "dataset_file_sha256": {"manifest.json": "frozen"},
        "candidate_artifact_sha256": {},
    }
    with pytest.raises(ValueError, match="dataset file changed"):
        final.protected_frame("id_test", authorized=True, cfg=cfg, directory=tmp_path)


def test_safe_relative_degradation():
    assert final.relative_degradation(0, 1) is None
    assert final.relative_degradation(None, 1) is None
    assert final.relative_degradation(2, 3) == 0.5


def test_ordinary_scope_still_rejects_tests():
    with pytest.raises(ValueError, match="protected"):
        Scope("id_test", "development")
    with pytest.raises(ValueError, match="protected"):
        Scope("ood_test", "development")


def test_tampered_protocol_rejected_before_access(tmp_path):
    path = tmp_path / "phase3d.json"
    path.write_text('{"version":"phase3d-v1"}', encoding="utf-8")
    with pytest.raises(ValueError, match="hash mismatch"):
        final.frozen_config(path)
