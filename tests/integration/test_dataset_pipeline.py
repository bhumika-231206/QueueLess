from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest

from queueless.data.bundle import validate_bundle
from queueless.data.configuration import GenerationConfig, RunAssignment, load_config
from queueless.data.generation import authorize_config, generate
from queueless.data.manifests import file_hash, save_manifest
from queueless.data.serialization import read_json
from queueless.domain import ArrivalRateSegment, ContractError, SimulationScenario
from queueless.simulation import simulate


@pytest.fixture
def generation_config(tiny_scenario: SimulationScenario) -> GenerationConfig:
    scenario = replace(
        tiny_scenario,
        arrival_segments=(
            ArrivalRateSegment(start_seconds=0, end_seconds=40, arrivals_per_minute=60),
        ),
    )
    return GenerationConfig(
        version="1.0.0",
        profile="pilot",
        dataset_id="unit-fixture-only",
        master_seed=12345,
        origin=datetime(2026, 1, 1, tzinfo=UTC),
        scenarios=(scenario,),
        runs=(
            RunAssignment(
                scenario_id=scenario.scenario_id, replication_index=0, partition="train"
            ),
            RunAssignment(
                scenario_id=scenario.scenario_id,
                replication_index=1,
                partition="validation",
            ),
        ),
    )


@pytest.fixture
def generated(tmp_path: Path, generation_config: GenerationConfig) -> Path:
    destination = tmp_path / "dataset"
    generate(generation_config, destination)
    return destination


def test_generation_roundtrip_and_repeat(
    generated: Path, generation_config: GenerationConfig, tmp_path: Path
) -> None:
    first = validate_bundle(generated)
    second = generate(generation_config, tmp_path / "repeat")
    assert first["valid"]
    assert first["logical_digest"] == second["logical_digest"]
    assert first["record_count"] == second["record_count"]
    assert file_hash(generated / "observations.csv") == file_hash(
        tmp_path / "repeat/observations.csv"
    )
    assert file_hash(generated / "observations.parquet") == file_hash(
        tmp_path / "repeat/observations.parquet"
    )


@pytest.mark.parametrize(
    "name",
    [
        "observations.csv",
        "observations.parquet",
        "splits.csv",
        "quality.json",
        "manifest.json",
    ],
)
def test_tampering_detected(generated: Path, name: str) -> None:
    with (generated / name).open("ab") as handle:
        handle.write(b"tampered")
    with pytest.raises(ContractError):
        validate_bundle(generated)


def test_manifest_path_reference_rejected(generated: Path) -> None:
    manifest = read_json(generated / "manifest.json")
    manifest["files"]["../external"] = manifest["files"].pop("observations.csv")
    save_manifest(generated, manifest)
    with pytest.raises(ContractError, match="references"):
        validate_bundle(generated)


def test_refuse_overwrite_and_unapproved_research_configuration(
    generated: Path, generation_config: GenerationConfig, tmp_path: Path
) -> None:
    with pytest.raises(ContractError, match="overwrite"):
        generate(generation_config, generated)
    config = load_config(
        Path(__file__).resolve().parents[2] / "configs/datasets/research_v1.json"
    )
    authorize_config(config)
    altered = replace(config, master_seed=config.master_seed + 1)
    with pytest.raises(ContractError, match="exact approved"):
        generate(altered, tmp_path / "research")
    assert not (tmp_path / "research").exists()


def test_observation_only_retention(tiny_scenario: SimulationScenario) -> None:
    full = simulate(tiny_scenario, arrival_schedule=(0, 1, 2))
    observations_only = simulate(
        tiny_scenario, arrival_schedule=(0, 1, 2), retain_events=False
    )
    assert observations_only.events == ()
    assert observations_only.observations == full.observations
    assert observations_only.metrics == full.metrics


def test_failed_generation_does_not_publish(
    tmp_path: Path, generation_config: GenerationConfig, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(*args, **kwargs):
        raise ContractError("injected serialization failure")

    monkeypatch.setattr("queueless.data.generation.ObservationCSVWriter.write", fail)
    with pytest.raises(ContractError):
        generate(generation_config, tmp_path / "failed")
    assert not (tmp_path / "failed").exists()
    assert not list(tmp_path.glob(".dataset-stage-*"))


@pytest.mark.parametrize("field", ["provenance", "configuration_fingerprints", "runs"])
def test_semantic_manifest_corruption(generated: Path, field: str) -> None:
    manifest = read_json(generated / "manifest.json")
    if field == "provenance":
        manifest[field]["run_ids"] = []
    elif field == "runs":
        manifest[field][0]["metadata"]["master_seed"] += 1
    else:
        manifest[field] = {}
    save_manifest(generated, manifest)
    with pytest.raises(ContractError):
        validate_bundle(generated)


def test_split_change_rejected_even_with_updated_checksum(generated: Path) -> None:
    path = generated / "splits.csv"
    path.write_text(path.read_text().replace("train", "test"), newline="\n")
    manifest = read_json(generated / "manifest.json")
    manifest["files"]["splits.csv"] = {
        "sha256": file_hash(path),
        "bytes": path.stat().st_size,
    }
    save_manifest(generated, manifest)
    with pytest.raises(ContractError, match="schedule"):
        validate_bundle(generated)


def test_empty_runs_are_preserved(
    tmp_path: Path, generation_config: GenerationConfig
) -> None:
    scenario = generation_config.scenarios[0]
    scenario = replace(
        scenario,
        arrival_segments=tuple(
            replace(segment, arrivals_per_minute=0)
            for segment in scenario.arrival_segments
        ),
    )
    config = replace(generation_config, scenarios=(scenario,))
    result = generate(config, tmp_path / "empty")
    quality = validate_bundle(tmp_path / "empty")["quality"]
    assert result["record_count"] == 0
    assert len(result["runs"]) == 2
    assert quality["by_configuration"][scenario.scenario_id]["observations"] == 0
    assert set(quality["by_partition"]) == {"train", "validation"}
