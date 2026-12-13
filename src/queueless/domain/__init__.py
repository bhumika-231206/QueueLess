"""Framework-independent QueueLess contracts."""

from queueless.domain.configuration import (
    ArrivalRateSegment,
    CounterAvailabilityEvent,
    QueueLocationConfig,
    ServiceCounterConfig,
    ServiceTimeConfig,
    SimulationScenario,
)
from queueless.domain.enums import (
    OBSERVATION_SCHEMA_VERSION,
    ClosingPolicy,
    IncompleteReason,
    OutcomeStatus,
    ScenarioKind,
    ServiceDistribution,
    SourceType,
)
from queueless.domain.observations import (
    ArrivalFeatures,
    QueueObservation,
    extract_arrival_features,
)
from queueless.domain.provenance import (
    DatasetProvenance,
    SeedStream,
    SimulationRunMetadata,
    SoftwareVersion,
)
from queueless.domain.validation import ContractError

__all__ = [
    "OBSERVATION_SCHEMA_VERSION",
    "ArrivalFeatures",
    "ArrivalRateSegment",
    "ClosingPolicy",
    "ContractError",
    "CounterAvailabilityEvent",
    "DatasetProvenance",
    "IncompleteReason",
    "OutcomeStatus",
    "QueueLocationConfig",
    "QueueObservation",
    "ScenarioKind",
    "SeedStream",
    "ServiceCounterConfig",
    "ServiceDistribution",
    "ServiceTimeConfig",
    "SimulationRunMetadata",
    "SimulationScenario",
    "SoftwareVersion",
    "SourceType",
    "extract_arrival_features",
]
