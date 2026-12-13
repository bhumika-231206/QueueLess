"""Results separate reproducible event content from execution metadata."""

from dataclasses import dataclass

from queueless.domain import DatasetProvenance, QueueObservation, SimulationRunMetadata
from queueless.simulation.metrics import SimulationMetrics
from queueless.simulation.recording import SimulationEvent


@dataclass(frozen=True)
class SimulationResult:
    observations: tuple[QueueObservation, ...]
    events: tuple[SimulationEvent, ...]
    metrics: SimulationMetrics
    run: SimulationRunMetadata
    provenance: DatasetProvenance
    summary_only: bool
