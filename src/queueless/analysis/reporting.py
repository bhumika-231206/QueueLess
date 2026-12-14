"""Reproducible structural and scientific evidence for permitted scopes."""

import threading
import time
from pathlib import Path

import numpy as np
import psutil

from queueless.analysis.access import load
from queueless.analysis.aggregation import run_table
from queueless.analysis.contracts import PROTOCOL, ROOT, Scope, protocol
from queueless.analysis.descriptive import describe
from queueless.analysis.features import audit
from queueless.analysis.figures import generate_figures
from queueless.analysis.inference import bootstrap_mean, contrast, stratified_run_mean
from queueless.analysis.queueing import annotate, comparable_burst
from queueless.analysis.survival import km, restricted
from queueless.data.manifests import environment, file_hash, source_inventory
from queueless.data.serialization import digest, write_json


def clean(value):
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not np.isfinite(value):
        return None
    return value


def calculate(data) -> tuple[dict, float]:
    frame = annotate(data.frame, data.scenarios)
    runs = run_table(frame)
    settings = protocol()
    seed = settings["bootstrap_seed"]
    results = {
        "overall": describe(frame),
        "by_family": {},
        "by_configuration": {},
        "run_weighted": {},
        "restricted": {},
        "survival": {},
        "contrasts": {},
        "queue_conditions": {},
        "regimes": {},
        "feature_audit": audit(),
    }
    for key, g in frame.groupby("family", sort=True):
        results["by_family"][key] = describe(g)
    for key, g in frame.groupby("scenario_id", sort=True):
        results["by_configuration"][key] = describe(g)
    tick = time.perf_counter()
    for col in ("mean_wait", "p95_wait", "censored_fraction", "queue_wait_spearman"):
        results["run_weighted"][col] = stratified_run_mean(runs, col, seed)
    for i, (name, g) in enumerate(runs.groupby("scenario_id", sort=True)):
        results["by_configuration"][name]["run_inference"] = {
            k: bootstrap_mean(g[k], seed=seed + i)
            for k in (
                "mean_wait",
                "p95_wait",
                "censored_fraction",
                "queue_wait_spearman",
            )
        }
    for horizon in (15, 5, 30):
        results["restricted"][str(horizon)] = {
            name: restricted(g, horizon, seed + i)
            for i, (name, g) in enumerate(frame.groupby("scenario_id", sort=True))
        }
    for i, ((name, band), g) in enumerate(
        frame.groupby(["scenario_id", "arrival_band"], sort=True)
    ):
        results["survival"][f"{name}/{band}"] = km(g, seed + i)
        if i % 28 == 0:
            print(f"survival strata processed: {i}", flush=True)
    for i, variant in enumerate("ABCD"):
        a = f"arrival_burst-{variant}"
        b = f"normal_weekday-{variant}"
        if (
            a in data.scenarios
            and b in data.scenarios
            and comparable_burst(data.scenarios[b], data.scenarios[a])
        ):
            results["contrasts"][variant] = contrast(
                runs.loc[runs.scenario_id == a, "mean_wait"],
                runs.loc[runs.scenario_id == b, "mean_wait"],
                seed + i,
            )
        else:
            results["contrasts"][variant] = {
                "reason": "non-arrival parameters do not match"
            }
    for (family, variant, count), g in frame.loc[
        frame.queue.isin([0, 1, 3, 5])
    ].groupby(["family", "variant", "queue"], sort=True):
        if len(g) >= 30 and g.run_id.nunique() >= 10:
            results["queue_conditions"][f"{family}/{variant}/q={count}"] = {
                "rows": len(g),
                "known": int(g.wait.notna().sum()),
                "equal_run": bootstrap_mean(g.groupby("run_id").wait.mean(), seed=seed),
            }
    bootstrap_seconds = time.perf_counter() - tick
    for regime, g in frame.groupby("regime", sort=True):
        results["regimes"][regime] = describe(g)
    results["extremes"] = {
        "maximum_known_wait_minutes": float(frame.wait.max()),
        "maximum_completed_service_minutes": float(frame.service.max()),
        "policy": "all valid extremes retained",
    }
    return clean(results), bootstrap_seconds


def run(scope: Scope | None = None, output: Path | None = None) -> dict:
    scope = scope or Scope()
    output = output or ROOT / f"artifacts/analysis/{scope.partition}"
    if output.resolve().is_relative_to((ROOT / "data").resolve()):
        raise ValueError("analysis cannot write inside frozen data")
    started = time.perf_counter()
    process = psutil.Process()
    peak_rss = [process.memory_info().rss]
    stop = threading.Event()

    def monitor():
        while not stop.wait(0.05):
            peak_rss[0] = max(peak_rss[0], process.memory_info().rss)

    worker = threading.Thread(target=monitor, daemon=True)
    worker.start()
    data = load(scope)
    results, bootstrap_seconds = calculate(data)
    output.mkdir(parents=True, exist_ok=True)
    frame = annotate(data.frame, data.scenarios)
    runs = run_table(frame)
    figures = generate_figures(
        frame, runs, results, output / "figures", scope.partition
    )
    stop.set()
    worker.join()
    peak = max(peak_rss[0], process.memory_info().rss)
    evidence = {
        "version": "1.0.0",
        "scope": {"partition": scope.partition, "purpose": scope.purpose},
        "dataset_logical_digest": data.logical_digest,
        "protocol_sha256": file_hash(PROTOCOL),
        "settings": protocol(),
        "results": results,
        "results_digest": digest(results),
        "source": source_inventory(),
        "environment": environment(),
        "analysis_lock_sha256": file_hash(ROOT / "requirements/windows-py312.lock"),
        "figures": figures,
        "performance": {
            "total_seconds": time.perf_counter() - started,
            "bootstrap_and_survival_seconds": bootstrap_seconds,
            "sampled_peak_rss_bytes": peak,
            "memory_limitations": "RSS sampled every 50 ms, not guaranteed exact peak; includes interpreter/native allocations but excludes notebook kernels. Bootstrap stage includes summary calculation.",
        },
    }
    write_json(output / "evidence.json", evidence)
    runs.to_csv(output / "run_summaries.csv", index=False)
    return evidence
