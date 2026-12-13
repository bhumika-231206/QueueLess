"""Cross-record validation without modifying records or generating datasets."""

from queueless.domain import (
    ClosingPolicy,
    DatasetProvenance,
    IncompleteReason,
    QueueLocationConfig,
    QueueObservation,
    SimulationRunMetadata,
    SimulationScenario,
    SourceType,
)
from queueless.domain.validation import require, typed_tuple, unique


def validate_dataset(
    observations: tuple[QueueObservation, ...],
    *,
    provenance: DatasetProvenance,
    locations: tuple[QueueLocationConfig, ...],
    scenarios: tuple[SimulationScenario, ...] = (),
    runs: tuple[SimulationRunMetadata, ...] = (),
) -> None:
    """Validate a single-source dataset and its complete declared run manifest.

    Empty observation collections are valid, including zero-arrival runs.
    The supplied run manifest must match provenance exactly; unused runs may exist.
    """
    require(isinstance(provenance, DatasetProvenance), "invalid provenance")
    for values, kind, field in (
        (observations, QueueObservation, "observations"),
        (locations, QueueLocationConfig, "locations"),
        (scenarios, SimulationScenario, "scenarios"),
        (runs, SimulationRunMetadata, "runs"),
    ):
        typed_tuple(values, kind, field)
    unique(tuple(o.observation_id for o in observations), "observation_id")
    unique(tuple(loc.location_id for loc in locations), "location_id")
    unique(tuple(s.scenario_id for s in scenarios), "scenario_id")
    unique(tuple(r.run_id for r in runs), "run_id")
    location_map = {loc.location_id: loc for loc in locations}
    scenario_map = {s.scenario_id: s for s in scenarios}
    run_map = {r.run_id: r for r in runs}
    require(set(run_map) == set(provenance.run_ids), "provenance run manifest mismatch")
    if provenance.source_type is SourceType.REAL:
        require(
            not scenarios and not runs, "real dataset cannot have simulation metadata"
        )
    for scenario in scenarios:
        require(
            location_map.get(scenario.location.location_id) == scenario.location,
            f"scenario {scenario.scenario_id}: location configuration mismatch",
        )
    replication_keys: set[tuple[str, int, int]] = set()
    stream_keys: set[tuple[str, int]] = set()
    for run in runs:
        require(run.scenario_id in scenario_map, f"run {run.run_id}: unknown scenario")
        scenario = scenario_map[run.scenario_id]
        require(
            run.location_id == scenario.location.location_id,
            f"run {run.run_id}: location mismatch",
        )
        require(
            run.configuration_fingerprint == scenario.configuration_fingerprint(),
            f"run {run.run_id}: configuration fingerprint mismatch",
        )
        require(
            run.schema_version == provenance.schema_version,
            f"run {run.run_id}: schema mismatch",
        )
        require(
            run.executed_at <= provenance.created_at,
            f"run {run.run_id}: dataset predates execution",
        )
        elapsed = (run.simulated_end_time - run.simulated_start_time).total_seconds()
        require(
            scenario.duration_seconds
            <= elapsed
            <= scenario.duration_seconds + scenario.max_drain_seconds,
            f"run {run.run_id}: invalid run horizon",
        )
        if scenario.closing_policy is ClosingPolicy.CENSOR:
            require(
                elapsed == scenario.duration_seconds,
                f"run {run.run_id}: censor horizon mismatch",
            )
        key = (run.scenario_id, run.master_seed, run.replication_index)
        require(key not in replication_keys, f"run {run.run_id}: duplicate replication")
        replication_keys.add(key)
        for stream in run.streams:
            stream_key = (run.scenario_id, stream.seed)
            require(
                stream_key not in stream_keys,
                f"run {run.run_id}: reused replication stream",
            )
            stream_keys.add(stream_key)
    for observation in observations:
        prefix = f"observation {observation.observation_id}"
        require(
            observation.source_type is provenance.source_type,
            f"{prefix}: source mismatch",
        )
        require(
            observation.schema_version == provenance.schema_version,
            f"{prefix}: schema mismatch",
        )
        require(observation.location_id in location_map, f"{prefix}: unknown location")
        location = location_map[observation.location_id]
        if observation.active_counters is not None:
            require(
                observation.active_counters <= location.configured_counters,
                f"{prefix}: active counters exceed configured counters",
            )
        if observation.source_type is SourceType.REAL:
            require(
                observation.observation_end_time <= provenance.created_at,
                f"{prefix}: dataset predates observation",
            )
            continue
        require(observation.run_id in run_map, f"{prefix}: unknown run")
        run = run_map[observation.run_id]
        require(
            observation.scenario_id == run.scenario_id
            and observation.location_id == run.location_id,
            f"{prefix}: run/scenario/location mismatch",
        )
        scenario = scenario_map[run.scenario_id]
        arrival_offset = (
            observation.arrival_time - run.simulated_start_time
        ).total_seconds()
        require(
            0 <= arrival_offset < scenario.duration_seconds,
            f"{prefix}: arrival outside admission window",
        )
        require(
            observation.observation_end_time <= run.simulated_end_time,
            f"{prefix}: observation beyond run end",
        )
        if observation.incomplete_reason is IncompleteReason.CLOSING:
            cutoff_offset = (
                observation.observation_end_time - run.simulated_start_time
            ).total_seconds()
            require(
                cutoff_offset == scenario.duration_seconds,
                f"{prefix}: closing cutoff mismatch",
            )
