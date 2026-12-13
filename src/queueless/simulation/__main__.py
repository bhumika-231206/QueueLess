"""Run one synthetic scenario without exporting observations or datasets."""

import argparse
from time import perf_counter

from queueless.domain import ScenarioKind
from queueless.simulation import make_scenario, simulate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scenario",
        choices=[kind.value for kind in ScenarioKind],
        default="normal_weekday",
    )
    parser.add_argument("--seed", type=int, default=20261214)
    args = parser.parse_args()
    scenario = make_scenario(ScenarioKind(args.scenario))
    started = perf_counter()
    result = simulate(scenario, master_seed=args.seed, summary_only=True)
    elapsed = perf_counter() - started
    metrics = result.metrics
    print(f"Scenario: {scenario.scenario_id} (synthetic assumptions)")
    print(f"Configuration fingerprint: {result.run.configuration_fingerprint}")
    print(f"Master seed: {args.seed}; replication: 0")
    values = (
        ("Total arrivals", metrics.total_arrivals, "customers"),
        ("Completed customers", metrics.completed_customers, "customers"),
        ("Unfinished customers", metrics.unfinished_customers, "customers"),
        ("Mean waiting time", metrics.mean_wait_minutes, "minutes"),
        ("Median waiting time", metrics.median_wait_minutes, "minutes"),
        ("P90 waiting time", metrics.p90_wait_minutes, "minutes"),
        ("P95 waiting time", metrics.p95_wait_minutes, "minutes"),
        ("Maximum queue length", metrics.maximum_queue_length, "customers"),
        (
            "Time-weighted average queue length",
            metrics.average_queue_length,
            "customers",
        ),
        (
            "Operational counter utilization",
            metrics.operational_utilization,
            "fraction",
        ),
        ("Configured counter utilization", metrics.configured_utilization, "fraction"),
        ("Throughput", metrics.throughput_per_hour, "completions/hour"),
    )
    for name, value, units in values:
        rendered = (
            "undefined"
            if value is None
            else str(value)
            if isinstance(value, int)
            else f"{value:.6f}"
        )
        print(f"{name}: {rendered} {units}")
    print(
        f"Known waits: {metrics.known_wait_count}; censored waits: {metrics.censored_wait_count}"
    )
    print(
        f"Measurement window: {scenario.warmup_seconds:g} to {scenario.duration_seconds:g} seconds"
    )
    print(f"Execution time: {elapsed:.6f} seconds")


if __name__ == "__main__":
    main()
