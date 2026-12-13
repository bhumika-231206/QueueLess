"""Write versioned deterministic configuration files; never simulate observations."""

from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

from queueless.data.configuration import GenerationConfig, RunAssignment
from queueless.data.csv_io import OBSERVATION_COLUMNS
from queueless.data.serialization import digest, encode, write_json
from queueless.domain import (
    ArrivalRateSegment,
    CounterAvailabilityEvent,
    ScenarioKind,
    ServiceDistribution,
    ServiceTimeConfig,
    SimulationScenario,
)
from queueless.simulation import make_scenario


def variant(kind: ScenarioKind, label: str) -> SimulationScenario:
    distributions = {
        "A": (ServiceDistribution.EXPONENTIAL, 180, None, 1.0),
        "B": (ServiceDistribution.DETERMINISTIC, 120, None, 0.8),
        "C": (ServiceDistribution.LOGNORMAL, 150, 0.3, 0.9),
        "D": (ServiceDistribution.EXPONENTIAL, 240, None, 1.1),
        "H": (ServiceDistribution.LOGNORMAL, 240, 1.0, 1.2),
    }
    dist, mean, cv, scale = distributions[label]
    scenario = make_scenario(
        kind, distribution=dist, mean_service_seconds=mean, coefficient_of_variation=cv
    )
    segments = tuple(
        replace(s, arrivals_per_minute=min(2, max(0.25, s.arrivals_per_minute * scale)))
        for s in scenario.arrival_segments
    )
    if kind is ScenarioKind.ARRIVAL_BURST and label != "A":
        start, duration = {
            "B": (3600, 300),
            "C": (7200, 900),
            "D": (9000, 1200),
            "H": (6600, 1200),
        }[label]
        segments = (
            ArrivalRateSegment(
                start_seconds=0, end_seconds=start, arrivals_per_minute=0.5 * scale
            ),
            ArrivalRateSegment(
                start_seconds=start, end_seconds=start + duration, arrivals_per_minute=2
            ),
            ArrivalRateSegment(
                start_seconds=start + duration,
                end_seconds=14400,
                arrivals_per_minute=0.5 * scale,
            ),
        )
    changes = scenario.availability_events
    if kind is ScenarioKind.COUNTER_BREAKDOWN and label != "A":
        start, duration = {
            "B": (3600, 900),
            "C": (7200, 2400),
            "D": (9000, 3600),
            "H": (6000, 3600),
        }[label]
        changes = (
            CounterAvailabilityEvent(
                at_seconds=start, counter_id="counter-1", operational=False
            ),
            CounterAvailabilityEvent(
                at_seconds=start + duration, counter_id="counter-1", operational=True
            ),
        )
    counters = scenario.location.counters
    if label == "C":
        counters = tuple(
            replace(
                c,
                initially_operational=i
                < (1 if kind is ScenarioKind.UNDERSTAFFING else 2),
            )
            for i, c in enumerate(counters)
        )
    # Keep comparisons controlled; all families see each service-distribution variant.
    counters = tuple(
        replace(
            c,
            service_time=ServiceTimeConfig(
                distribution=dist, mean_seconds=mean, coefficient_of_variation=cv
            ),
        )
        for c in counters
    )
    location = replace(scenario.location, counters=counters)
    payload = encode(location)
    del payload["location_id"]
    location = replace(
        location, location_id="synthetic-location-" + digest(payload)[:12]
    )
    return replace(
        scenario,
        scenario_id=f"{kind.value}-{label}",
        location=location,
        arrival_segments=segments,
        availability_events=changes,
    )


def build(profile: str) -> GenerationConfig:
    scenarios, runs = [], []
    labels = ("A", "B", "H") if profile == "pilot" else ("A", "B", "C", "D", "H")
    for kind in ScenarioKind:
        for label in labels:
            scenario = variant(kind, label)
            scenarios.append(scenario)
            if profile == "pilot":
                partitions = {
                    "A": ("train", "validation"),
                    "B": ("train",),
                    "H": ("test",),
                }[label]
            elif label == "H":
                partitions = ("ood_test",) * 20
            else:
                nval = 3 if label in ("A", "C") else 2
                partitions = (
                    ("train",) * 15 + ("validation",) * nval + ("id_test",) * (5 - nval)
                )
            for partition in partitions:
                runs.append(
                    RunAssignment(
                        scenario_id=scenario.scenario_id,
                        replication_index=len(runs),
                        partition=partition,
                    )
                )
    return GenerationConfig(
        version="1.0.0",
        profile=profile,
        dataset_id=f"queueless-{profile}-v1",
        master_seed=2026121401 if profile == "pilot" else 2026121402,
        origin=datetime(2026, 1, 1, tzinfo=UTC),
        scenarios=tuple(scenarios),
        runs=tuple(runs),
    )


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    target = root / "configs" / "datasets"
    target.mkdir(parents=True, exist_ok=True)
    for profile in ("pilot", "research"):
        config = build(profile)
        write_json(target / f"{profile}_v1.json", config)
        print(
            f"{profile}: {len(config.scenarios)} configurations, {len(config.runs)} runs, expected {config.expected_observations:.1f} observations; no simulations executed"
        )
    templates = root / "templates"
    templates.mkdir(exist_ok=True)
    (templates / "real_observations.csv").write_text(
        ",".join(OBSERVATION_COLUMNS) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
