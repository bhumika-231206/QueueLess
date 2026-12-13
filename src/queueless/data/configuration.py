"""Versioned generation specifications wrap existing scenario contracts."""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from queueless.data.serialization import decode, digest, encode, read_json
from queueless.domain import SeedStream, SimulationScenario
from queueless.domain.validation import (
    count,
    identifier,
    require,
    typed_tuple,
    unique,
    utc,
)


def design_signature(scenario: SimulationScenario) -> str:
    payload = encode(scenario)
    del payload["scenario_id"]
    del payload["kind"]
    location = payload["location"]
    del location["location_id"]
    del location["timezone_label"]
    counters = location["counters"]
    mapping = {c["counter_id"]: i for i, c in enumerate(counters)}
    for counter in counters:
        del counter["counter_id"]
    for change in payload["availability_events"]:
        change["counter_id"] = mapping[change["counter_id"]]
    return digest({"format": "queueless-design-v1", "behavior": payload})


@dataclass(frozen=True, kw_only=True)
class RunAssignment:
    scenario_id: str
    replication_index: int
    partition: str

    def __post_init__(self) -> None:
        identifier(self.scenario_id, "scenario_id")
        count(self.replication_index, "replication_index")
        require(
            self.partition in ("train", "validation", "test", "id_test", "ood_test"),
            "invalid partition",
        )


@dataclass(frozen=True, kw_only=True)
class GenerationConfig:
    version: str
    profile: str
    dataset_id: str
    master_seed: int
    origin: datetime
    scenarios: tuple[SimulationScenario, ...]
    runs: tuple[RunAssignment, ...]

    def __post_init__(self) -> None:
        require(self.version == "1.0.0", "unsupported generation config version")
        require(self.profile in ("pilot", "research"), "invalid profile")
        identifier(self.dataset_id, "dataset_id")
        SeedStream(name="master", seed=self.master_seed)
        utc(self.origin, "origin")
        typed_tuple(self.scenarios, SimulationScenario, "scenarios")
        typed_tuple(self.runs, RunAssignment, "runs")
        require(bool(self.scenarios) and bool(self.runs), "empty generation schedule")
        unique(tuple(s.scenario_id for s in self.scenarios), "scenario_id")
        unique(
            tuple(design_signature(s) for s in self.scenarios),
            "behavioral configurations",
        )
        unique(
            tuple(r.replication_index for r in self.runs), "global replication indices"
        )
        scenarios = {s.scenario_id: s for s in self.scenarios}
        locations = {}
        for scenario in self.scenarios:
            location = scenario.location
            require(
                location.location_id not in locations
                or locations[location.location_id] == location,
                "location configuration collision",
            )
            locations[location.location_id] = location
        partitions = {r.partition for r in self.runs}
        allowed = (
            {"train", "validation", "test"}
            if self.profile == "pilot"
            else {"train", "validation", "id_test", "ood_test"}
        )
        require(partitions <= allowed, "partition incompatible with profile")
        heldout = "test" if self.profile == "pilot" else "ood_test"
        per_config: dict[str, set[str]] = {}
        for run in self.runs:
            require(run.scenario_id in scenarios, "unknown scenario in schedule")
            per_config.setdefault(run.scenario_id, set()).add(run.partition)
        require(set(per_config) == set(scenarios), "unused scenario configuration")
        for membership in per_config.values():
            require(
                heldout not in membership or membership == {heldout},
                "held-out configuration leaked into development",
            )
            if "id_test" in membership:
                require(
                    "train" in membership,
                    "ID test must use a familiar training configuration",
                )

    @property
    def expected_observations(self) -> float:
        rates = {
            s.scenario_id: sum(
                (a.end_seconds - a.start_seconds) * a.arrivals_per_minute / 60
                for a in s.arrival_segments
            )
            for s in self.scenarios
        }
        return sum(rates[r.scenario_id] for r in self.runs)


def load_config(path: Path) -> GenerationConfig:
    return decode(GenerationConfig, read_json(path))
