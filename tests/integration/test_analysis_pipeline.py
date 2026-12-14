from pathlib import Path

import pandas as pd
import pytest

from queueless.analysis import access
from queueless.analysis.contracts import Scope
from queueless.analysis.reporting import clean
from queueless.data.serialization import read_json
from queueless.domain import ContractError


def test_identity_rejects_changed_manifest(tmp_path: Path):
    (tmp_path / "manifest.json").write_text("{}")
    with pytest.raises(ContractError, match="frozen"):
        access.identity(tmp_path)


def test_structural_receipt_hides_outcomes(monkeypatch):
    monkeypatch.setattr(access, "identity", lambda directory: {})
    monkeypatch.setattr(
        access,
        "validate_bundle",
        lambda directory: {
            "valid": True,
            "record_count": 10,
            "logical_digest": "abc",
            "quality": {"test_waits": "protected"},
        },
    )
    assert set(access.verify()) == {"valid", "record_count", "logical_digest"}


def test_loader_filters_before_return(monkeypatch):
    from dataclasses import replace
    from datetime import UTC, datetime

    from queueless.domain import OutcomeStatus, QueueObservation, SourceType

    config = read_json(Path("configs/datasets/pilot_v1.json"))
    scenario = config["scenarios"][0]["scenario_id"]
    meta = {
        "run_id": "train-run",
        "scenario_id": scenario,
        "simulated_start_time": "2026-01-01T00:00:00Z",
        "simulated_end_time": "2026-01-01T04:00:00Z",
    }
    monkeypatch.setattr(
        access,
        "identity",
        lambda d: {
            "configuration": config,
            "runs": [{"metadata": meta}],
            "logical_digest": "test",
        },
    )
    monkeypatch.setattr(
        access,
        "read_splits",
        lambda p: [
            {"run_id": "train-run", "partition": "train"},
            {"run_id": "secret-run", "partition": "id_test"},
        ],
    )
    t = datetime(2026, 1, 1, tzinfo=UTC)
    row = QueueObservation(
        observation_id="fixture",
        location_id="fixture",
        arrival_time=t,
        observation_end_time=t,
        queue_length_at_arrival=0,
        active_counters=1,
        source_type=SourceType.SYNTHETIC,
        outcome_status=OutcomeStatus.COMPLETED,
        service_start_time=t,
        service_end_time=t,
        scenario_id=scenario,
        run_id="train-run",
    )
    monkeypatch.setattr(
        access, "read_parquet", lambda p: iter([row, replace(row, run_id="secret-run")])
    )
    result = access.load(Scope())
    assert len(result.frame) == 1 and set(result.frame.run_id) == {"train-run"}


def test_clean_nonfinite_json():
    assert clean({"x": float("nan"), "y": float("inf")}) == {"x": None, "y": None}


def test_figures_generate_both_formats(tmp_path: Path):
    import numpy as np

    from queueless.analysis.figures import generate_figures

    frame = pd.DataFrame(
        {
            "wait": np.arange(40) / 10,
            "service": np.ones(40),
            "family": ["fixture"] * 40,
            "variant": ["A"] * 40,
            "queue": np.arange(40) % 4,
            "active": np.ones(40) * 2,
            "busy": np.ones(40),
            "rho": np.ones(40) * 0.5,
            "arrival_band": np.arange(40) % 8,
            "status": ["completed"] * 40,
        }
    )
    result = {
        "survival": {},
        "restricted": {"15": {"fixture-A": {"equal_run": {"estimate": 2}}}},
        "contrasts": {},
    }
    names = generate_figures(frame, None, result, tmp_path, "train")
    assert len(names) == 7
    for name in names:
        assert (tmp_path / f"{name}.png").stat().st_size > 1000
        svg = (tmp_path / f"{name}.svg").read_text()
        assert "research_v1" in svg and "train" in svg
