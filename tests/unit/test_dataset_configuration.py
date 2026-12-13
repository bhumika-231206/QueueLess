from dataclasses import replace
from pathlib import Path

import pytest

from queueless.data.configuration import (
    GenerationConfig,
    RunAssignment,
    design_signature,
    load_config,
)
from queueless.data.serialization import decode, encode
from queueless.domain import ContractError

ROOT = Path(__file__).resolve().parents[2]


def test_profiles_and_four_way_research_split() -> None:
    pilot = load_config(ROOT / "configs/datasets/pilot_v1.json")
    research = load_config(ROOT / "configs/datasets/research_v1.json")
    assert len(pilot.scenarios) == 21 and len(pilot.runs) == 28
    assert pilot.expected_observations == pytest.approx(3864)
    assert len(research.scenarios) == 35 and len(research.runs) == 700
    assert {
        p: sum(r.partition == p for r in research.runs)
        for p in ("train", "validation", "id_test", "ood_test")
    } == {"train": 420, "validation": 70, "id_test": 70, "ood_test": 140}
    assert decode(GenerationConfig, encode(pilot)) == pilot


def test_heldout_configuration_cannot_enter_training() -> None:
    config = load_config(ROOT / "configs/datasets/pilot_v1.json")
    heldout = next(r for r in config.runs if r.partition == "test")
    with pytest.raises(ContractError, match="held-out"):
        replace(
            config,
            runs=config.runs
            + (replace(heldout, replication_index=99, partition="train"),),
        )


def test_stream_indices_unique_across_scenarios() -> None:
    config = load_config(ROOT / "configs/datasets/pilot_v1.json")
    with pytest.raises(ContractError, match="replication"):
        replace(
            config,
            runs=(*config.runs[:-1], replace(config.runs[-1], replication_index=0)),
        )


def test_design_identity_ignores_descriptive_labels() -> None:
    config = load_config(ROOT / "configs/datasets/pilot_v1.json")
    scenario = config.scenarios[0]
    alias = replace(
        scenario,
        scenario_id="renamed",
        location=replace(scenario.location, location_id="renamed-location"),
    )
    assert design_signature(alias) == design_signature(scenario)
    with pytest.raises(ContractError, match="behavioral"):
        replace(
            config,
            scenarios=(*config.scenarios, alias),
            runs=(
                *config.runs,
                RunAssignment(
                    scenario_id="renamed", replication_index=99, partition="train"
                ),
            ),
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("version", "2"),
        ("profile", "unknown"),
        ("master_seed", True),
        ("runs", []),
        ("scenarios", []),
    ],
)
def test_strict_config_rejects_invalid_values(field: str, value: object) -> None:
    config = load_config(ROOT / "configs/datasets/pilot_v1.json")
    raw = encode(config)
    raw[field] = value
    with pytest.raises(ContractError):
        decode(GenerationConfig, raw)


def test_missing_extra_and_duplicate_json_fields(tmp_path: Path) -> None:
    for content in ('{"version":"1","version":"2"}', '{"master_seed":NaN}'):
        path = tmp_path / "bad.json"
        path.write_text(content)
        with pytest.raises(ContractError):
            load_config(path)
    raw = encode(load_config(ROOT / "configs/datasets/pilot_v1.json"))
    raw["unexpected"] = 1
    with pytest.raises(ContractError):
        decode(GenerationConfig, raw)
