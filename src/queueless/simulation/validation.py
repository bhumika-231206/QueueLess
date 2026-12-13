"""Bounded scientific checks; returns replication summaries, never bulk datasets."""

import argparse
import json
import math
import platform
import tracemalloc
from dataclasses import asdict, replace
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

import numpy as np

from queueless.domain import (
    ArrivalRateSegment,
    ClosingPolicy,
    ServiceDistribution,
    ServiceTimeConfig,
    SimulationScenario,
)
from queueless.simulation import make_scenario, simulate
from queueless.simulation.arrivals import poisson_arrivals
from queueless.simulation.random_streams import generator, stream_manifest
from queueless.simulation.service import sample_service

MASTER_SEED = 20261214
REPLICATIONS = 32
EXPECTED = {
    "mean_wait_minutes": 4.5,
    "average_queue_length": 0.9,
    "operational_utilization": 0.6,
    "throughput_per_hour": 12.0,
}


def benchmark_scenario(warmup_services: int = 2000) -> SimulationScenario:
    warmup = warmup_services * 180
    duration = warmup + 20000 * 180
    scenario = make_scenario(
        duration_seconds=duration,
        configured_counters=1,
        warmup_seconds=warmup,
        closing_policy=ClosingPolicy.DRAIN,
        max_drain_seconds=2000 * 180,
    )
    return replace(
        scenario,
        scenario_id=f"mm1-warmup-{warmup_services}",
        arrival_segments=(
            ArrivalRateSegment(
                start_seconds=0, end_seconds=duration, arrivals_per_minute=0.2
            ),
        ),
    )


def confidence(values: list[float]) -> dict[str, float]:
    mean = float(np.mean(values))
    se = float(np.std(values, ddof=1) / math.sqrt(len(values)))
    return {
        "mean": mean,
        "standard_error": se,
        "ci95_low": mean - 2.039513446 * se,
        "ci95_high": mean + 2.039513446 * se,
    }


def evaluate(values: list[float], expected: float, *, difference: bool = False) -> dict:
    result = confidence(values)
    error = abs(result["mean"] - (0 if difference else expected))
    limit = max(4 * result["standard_error"], 0.03 * expected)
    result.update(
        expected=0 if difference else expected,
        absolute_error=error,
        relative_error=error / expected,
        acceptance_limit=limit,
        precision_limit=0.10 * expected,
        passed=error <= limit and 4 * result["standard_error"] <= 0.10 * expected,
    )
    return result


def distribution_checks() -> dict:
    segments = (
        ArrivalRateSegment(start_seconds=0, end_seconds=600, arrivals_per_minute=0.25),
        ArrivalRateSegment(start_seconds=600, end_seconds=1200, arrivals_per_minute=0),
        ArrivalRateSegment(start_seconds=1200, end_seconds=1800, arrivals_per_minute=2),
    )
    counts = []
    for replication in range(REPLICATIONS):
        rng = generator(stream_manifest(20261215, replication)[0].seed)
        times = list(poisson_arrivals(segments, rng))
        counts.append(
            [sum(s.start_seconds <= t < s.end_seconds for t in times) for s in segments]
        )
    poisson = []
    for i, expected in enumerate((2.5, 0, 20)):
        samples = np.array(counts)[:, i]
        total_expected = expected * REPLICATIONS
        count_limit = 6 * math.sqrt(total_expected) + (1 if expected else 0)
        variance = float(np.var(samples, ddof=1))
        variance_limit = 6 * math.sqrt(
            expected / REPLICATIONS + 2 * expected**2 / (REPLICATIONS - 1)
        )
        poisson.append(
            {
                "segment": i,
                "expected_total": total_expected,
                "actual_total": int(sum(samples)),
                "count_limit": count_limit,
                "sample_variance": variance,
                "expected_variance": expected,
                "variance_limit": variance_limit,
                "passed": abs(sum(samples) - total_expected) <= count_limit
                and abs(variance - expected) <= variance_limit,
            }
        )
    service_results = []
    n, mean = 100000, 180.0
    for index, distribution in enumerate(ServiceDistribution):
        cv = 0.5 if distribution is ServiceDistribution.LOGNORMAL else None
        config = ServiceTimeConfig(
            distribution=distribution, mean_seconds=mean, coefficient_of_variation=cv
        )
        rng = generator(20261215 + index)
        values = np.array([sample_service(config, rng) for _ in range(n)])
        if distribution is ServiceDistribution.DETERMINISTIC:
            service_results.append(
                {
                    "distribution": distribution.value,
                    "sample_count": n,
                    "mean": float(np.mean(values)),
                    "passed": bool(np.all(values == mean)),
                }
            )
            continue

        def moment(
            k: int,
            distribution: ServiceDistribution = distribution,
            cv: float | None = cv,
        ) -> float:
            return (
                math.factorial(k) * mean**k
                if distribution is ServiceDistribution.EXPONENTIAL
                else mean**k * (1 + cv**2) ** (k * (k - 1) / 2)
            )

        mean_limit = 6 * math.sqrt((moment(2) - mean**2) / n)
        second_limit = 6 * math.sqrt((moment(4) - moment(2) ** 2) / n)
        median = (
            mean * math.log(2)
            if distribution is ServiceDistribution.EXPONENTIAL
            else mean / math.sqrt(1 + cv**2)
        )
        cdf = float(np.mean(values <= median))
        mean_actual, second_actual = float(np.mean(values)), float(np.mean(values**2))
        passed = (
            abs(mean_actual - mean) <= mean_limit
            and abs(second_actual - moment(2)) <= second_limit
            and abs(cdf - 0.5) <= 6 * math.sqrt(0.25 / n)
        )
        service_results.append(
            {
                "distribution": distribution.value,
                "sample_count": n,
                "mean": mean_actual,
                "expected_mean": mean,
                "mean_limit": mean_limit,
                "second_moment": second_actual,
                "expected_second_moment": moment(2),
                "second_moment_limit": second_limit,
                "cdf_at_median": cdf,
                "cdf_limit": 6 * math.sqrt(0.25 / n),
                "passed": passed,
            }
        )
    return {"master_seed": 20261215, "poisson": poisson, "service": service_results}


def one_benchmark(replication: int, warmup: int = 2000) -> dict:
    started = perf_counter()
    result = simulate(
        benchmark_scenario(warmup),
        master_seed=MASTER_SEED,
        replication_index=replication,
        summary_only=True,
    )
    metrics = asdict(result.metrics)
    metrics.update(
        replication=replication,
        seeds=[asdict(s) for s in result.run.streams],
        elapsed_seconds=perf_counter() - started,
    )
    metrics["little_product"] = (
        metrics["observed_arrival_rate_per_second"] * metrics["mean_wait_minutes"] * 60
    )
    metrics["little_residual"] = (
        metrics["average_queue_length"] - metrics["little_product"]
    )
    return metrics


def run_validation() -> dict:
    started = perf_counter()
    base, sensitivity = [], []
    for warmup, rows in ((2000, base), (4000, sensitivity)):
        for index in range(REPLICATIONS):
            rows.append(one_benchmark(index, warmup))
            if index in (0, 7, 15, 23, 31):
                print(
                    f"warmup={warmup}: {index + 1}/32 replications; elapsed={perf_counter() - started:.2f}s",
                    flush=True,
                )
    comparisons = {
        key: evaluate([r[key] for r in base], expected)
        for key, expected in EXPECTED.items()
    }
    warmup_comparisons = {
        key: evaluate(
            [
                long[key] - short[key]
                for short, long in zip(base, sensitivity, strict=True)
            ],
            expected,
            difference=True,
        )
        for key, expected in EXPECTED.items()
    }
    little = evaluate([r["little_residual"] for r in base], 0.9, difference=True)
    little["maximum_corrected_residual"] = max(
        abs(r["little_corrected_residual"]) for r in base + sensitivity
    )
    little["mean_product"] = float(np.mean([r["little_product"] for r in base]))
    little["mean_boundary_correction"] = float(
        np.mean([r["little_boundary_correction"] for r in base])
    )
    little["passed"] = little["passed"] and little["maximum_corrected_residual"] <= 1e-8
    distributions = distribution_checks()
    return {
        "protocol": "QueueSim-validation-v1",
        "master_seed": MASTER_SEED,
        "replication_indices": list(range(REPLICATIONS)),
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "numpy": version("numpy"),
            "simpy": version("simpy"),
        },
        "base_configuration_fingerprint": benchmark_scenario().configuration_fingerprint(),
        "sensitivity_configuration_fingerprint": benchmark_scenario(
            4000
        ).configuration_fingerprint(),
        "base": base,
        "sensitivity": sensitivity,
        "comparisons": comparisons,
        "warmup_comparisons": warmup_comparisons,
        "little_law": little,
        "distributions": distributions,
        "all_cohort_waits_known": all(
            r["censored_wait_count"] == 0 for r in base + sensitivity
        ),
        "elapsed_seconds": perf_counter() - started,
    }


def preliminary() -> dict:
    started = perf_counter()
    demo = simulate(make_scenario(), summary_only=True)
    demo_elapsed = perf_counter() - started
    first = one_benchmark(0)
    tracemalloc.start()
    simulate(make_scenario(), summary_only=True)
    _, demo_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    tracemalloc.start()
    simulate(benchmark_scenario(), summary_only=True)
    _, benchmark_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {
        "demo_elapsed_seconds": demo_elapsed,
        "demo_metrics": asdict(demo.metrics),
        "first_replication": first,
        "estimated_64_replication_seconds": first["elapsed_seconds"] * 64,
        "demo_python_peak_bytes": demo_peak,
        "benchmark_python_peak_bytes": benchmark_peak,
        "memory_note": "tracemalloc Python allocation peaks; separate instrumented runs, not total process RSS",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preliminary", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = preliminary() if args.preliminary else run_validation()
    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            result
            if args.preliminary
            else {
                key: result[key]
                for key in (
                    "comparisons",
                    "warmup_comparisons",
                    "little_law",
                    "elapsed_seconds",
                )
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
