"""Immutable audit metadata; simulated clock time is distinct from execution time."""

import re
from dataclasses import dataclass
from datetime import datetime

from queueless.domain.enums import OBSERVATION_SCHEMA_VERSION, SourceType
from queueless.domain.validation import (
    count,
    enum_value,
    identifier,
    require,
    typed_tuple,
    unique,
    utc,
)


@dataclass(frozen=True, kw_only=True)
class SeedStream:
    name: str
    seed: int

    def __post_init__(self) -> None:
        identifier(self.name, "stream name")
        count(self.seed, "seed")
        require(self.seed < 2**128, "seed must fit in 128 bits")


@dataclass(frozen=True, kw_only=True)
class SoftwareVersion:
    name: str
    version: str

    def __post_init__(self) -> None:
        identifier(self.name, "software name")
        identifier(self.version, "software version")


@dataclass(frozen=True, kw_only=True)
class SimulationRunMetadata:
    run_id: str
    scenario_id: str
    location_id: str
    replication_index: int
    simulated_start_time: datetime
    simulated_end_time: datetime
    executed_at: datetime
    master_seed: int
    streams: tuple[SeedStream, ...]
    configuration_fingerprint: str
    code_revision: str
    code_dirty: bool
    python_version: str
    software_versions: tuple[SoftwareVersion, ...]
    seed_strategy: str = "numpy-seedsequence-v1"
    schema_version: str = OBSERVATION_SCHEMA_VERSION

    def __post_init__(self) -> None:
        for field in (
            "run_id",
            "scenario_id",
            "location_id",
            "code_revision",
            "python_version",
            "seed_strategy",
        ):
            identifier(getattr(self, field), field)
        count(self.replication_index, "replication_index")
        SeedStream(name="master", seed=self.master_seed)
        require(type(self.code_dirty) is bool, "code_dirty must be bool")
        for field in ("simulated_start_time", "simulated_end_time", "executed_at"):
            utc(getattr(self, field), field)
        require(
            self.simulated_end_time > self.simulated_start_time,
            "run end must follow start",
        )
        require(
            self.schema_version == OBSERVATION_SCHEMA_VERSION,
            "unsupported run schema_version",
        )
        require(
            isinstance(self.configuration_fingerprint, str)
            and re.fullmatch(r"[0-9a-f]{64}", self.configuration_fingerprint)
            is not None,
            "invalid SHA-256 configuration fingerprint",
        )
        typed_tuple(self.streams, SeedStream, "streams")
        unique(tuple(s.name for s in self.streams), "stream names")
        unique(tuple(s.seed for s in self.streams), "stream seeds")
        require(
            {"arrivals", "service"} <= {s.name for s in self.streams},
            "arrival/service streams required",
        )
        typed_tuple(self.software_versions, SoftwareVersion, "software_versions")
        require(bool(self.software_versions), "software_versions cannot be empty")
        unique(tuple(v.name for v in self.software_versions), "software names")


@dataclass(frozen=True, kw_only=True)
class DatasetProvenance:
    dataset_id: str
    source_type: SourceType
    created_at: datetime
    method: str
    privacy_note: str
    run_ids: tuple[str, ...] = ()
    schema_version: str = OBSERVATION_SCHEMA_VERSION

    def __post_init__(self) -> None:
        for field in ("dataset_id", "method", "privacy_note"):
            identifier(getattr(self, field), field)
        enum_value(self.source_type, SourceType, "source_type")
        utc(self.created_at, "created_at")
        require(
            self.schema_version == OBSERVATION_SCHEMA_VERSION,
            "unsupported dataset schema_version",
        )
        typed_tuple(self.run_ids, str, "run_ids")
        for run_id in self.run_ids:
            identifier(run_id, "run_id")
        unique(self.run_ids, "run_ids")
        require(
            bool(self.run_ids) == (self.source_type is SourceType.SYNTHETIC),
            "source_type and run_ids disagree",
        )
