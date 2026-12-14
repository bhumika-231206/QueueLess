"""Frozen bounded experiment orchestration; train and validation only."""

import json
import threading
import time
from pathlib import Path

import numpy as np
import pandas as pd
import psutil
from threadpoolctl import threadpool_limits

from queueless.analysis.access import identity
from queueless.analysis.contracts import DATASET
from queueless.data.manifests import environment, file_hash, source_inventory
from queueless.data.serialization import digest, write_json
from queueless.evaluation.comparison import paired, probability_report, report
from queueless.evaluation.targets import construct
from queueless.ml.access import load, training_runs
from queueless.ml.artifacts import save_verified
from queueless.ml.baselines import BaselineBundle
from queueless.ml.contracts import (
    CONFIG_PATH,
    Budget,
    bounded,
    config,
    feature_identity,
    numerical_digest,
)
from queueless.ml.diagnostics import coefficients, latency, permutation, residuals
from queueless.ml.features import COLUMNS, RAW
from queueless.ml.pipelines import pipeline, probability, probability_pipeline
from queueless.ml.splits import assign_folds, subset_runs


def select_candidate(
    scores: dict[str, float], preference: list[str], band: float
) -> str:
    best = min(scores.values())
    return next(
        name for name in preference if name in scores and scores[name] <= best + band
    )


def execute(output: Path, stop_after_cv=False, spent_seconds: float = 0) -> dict:
    cfg = config()
    budget = Budget(cfg["budget_seconds"] - spent_seconds)
    output.mkdir(parents=True, exist_ok=True)
    if (output / "protocol.json").exists():
        raise ValueError("refuse to overwrite an experiment directory")
    manifest = identity()
    originals = {
        name: file_hash(DATASET / name)
        for name in (
            "manifest.json",
            "observations.parquet",
            "observations.csv",
            "splits.csv",
        )
    }
    mapping = assign_folds(training_runs(), cfg["seed"], cfg["folds"])
    if len(mapping) != 420:
        raise ValueError("unexpected frozen training run count")
    protocol = {
        "configuration": cfg,
        "config_sha256": file_hash(CONFIG_PATH),
        "feature_digest": feature_identity(),
        "feature_columns": list(COLUMNS),
        "folds": mapping,
        "fold_digest": digest(mapping),
        "comparison_pairs": [
            [f, b]
            for f in ("linear", "ridge", "forest", "xgboost")
            for b in ("queue_state", "workload")
        ]
        + [["queue_state", "workload"], ["selected_ml", "mmc"]],
        "dataset_logical_digest": manifest["logical_digest"],
        "dataset_file_hashes": originals,
        "lock_sha256": file_hash(
            DATASET.parents[2] / "requirements/windows-py312.lock"
        ),
        "source": source_inventory(),
        "environment": environment(),
    }
    write_json(output / "protocol.json", protocol)  # Receipt exists before first fit.
    del manifest
    train = construct(load("train")).reset_index(drop=True)
    if len(train) != 55639:
        raise ValueError("frozen train size mismatch")
    fold = train.run_id.map(mapping).to_numpy()
    X = train.loc[:, RAW]
    y = train.y15.to_numpy(float)
    timings = []
    counts = {"estimator_fits": 0, "baseline_fits": 0}
    peak = [0]
    done = threading.Event()

    def sample():
        process = psutil.Process()
        while not done.wait(0.05):
            peak[0] = max(peak[0], process.memory_info().rss)

    monitor = threading.Thread(target=sample, daemon=True)
    monitor.start()

    def fit(candidate, data, labels, tag, ablation=None):
        budget.check(tag)
        model = pipeline(candidate, cfg["seed"], ablation)
        start = time.perf_counter()
        with threadpool_limits(limits=cfg["threads"]):
            model.fit(data, labels)
        counts["estimator_fits"] += 1
        timings.append(
            {"stage": tag, "seconds": time.perf_counter() - start, "rows": len(data)}
        )
        budget.check(tag + " completion")
        return model

    def checkpoint(stage, value):
        write_json(
            output / "checkpoint.json",
            {"stage": stage, "counts": counts.copy(), "results": value},
        )
        print(
            json.dumps({"stage": stage, "fits": counts["estimator_fits"]}), flush=True
        )

    try:
        pilot_ids = subset_runs(train.loc[fold != 0], 0.25, cfg["seed"])
        pilot = (fold != 0) & train.run_id.isin(pilot_ids).to_numpy() & np.isfinite(y)
        for family in ("forest", "xgboost"):
            c = next(c for c in cfg["candidates"] if c["family"] == family)
            fit(c, X.loc[pilot], y[pilot], "representative_" + family)
        checkpoint("representative_fits_complete", timings.copy())
        oof = {c["id"]: np.full(len(train), np.nan) for c in cfg["candidates"]}
        clipping = {c["id"]: [] for c in cfg["candidates"]}
        baseline_oof = {}
        fold_sizes = []
        for k in range(cfg["folds"]):
            fit_rows = (fold != k) & np.isfinite(y)
            test_rows = fold == k
            fold_sizes.append(
                {
                    "fold": k,
                    "train_runs": int(train.loc[fold != k].run_id.nunique()),
                    "held_runs": int(train.loc[test_rows].run_id.nunique()),
                    "held_observations": int(test_rows.sum()),
                    "train_scoreable": int(fit_rows.sum()),
                    "held_scoreable": int(np.isfinite(y[test_rows]).sum()),
                }
            )
            bundle = BaselineBundle().fit(train.loc[fold != k])
            counts["baseline_fits"] += 1
            bp, _ = bundle.predict(train.loc[test_rows])
            for name, p in bp.items():
                baseline_oof.setdefault(name, np.full(len(train), np.nan))[
                    test_rows
                ] = p
            for candidate in cfg["candidates"]:
                model = fit(
                    candidate, X.loc[fit_rows], y[fit_rows], f"cv_{k}_{candidate['id']}"
                )
                raw = model.predict(X.loc[test_rows])
                p, clip = bounded(raw, 15)
                oof[candidate["id"]][test_rows] = p
                clipping[candidate["id"]].append(
                    {"fold": k, "fraction": clip, "rows": int(test_rows.sum())}
                )
            checkpoint(f"fold_{k}_complete", fold_sizes)
        search = {
            c["id"]: {
                "configuration": c,
                "metrics": report(train, "y15", oof[c["id"]]),
                "clipping_by_fold": clipping[c["id"]],
            }
            for c in cfg["candidates"]
        }
        winners = {}
        for family in ("linear", "ridge", "forest", "xgboost"):
            candidates = [c for c in cfg["candidates"] if c["family"] == family]
            winners[family] = min(
                candidates,
                key=lambda c: (
                    search[c["id"]]["metrics"]["customer_weighted"]["mae"],
                    c["id"],
                ),
            )
        diagnostic_candidate = min(
            winners.values(),
            key=lambda c: (
                search[c["id"]]["metrics"]["customer_weighted"]["mae"],
                c["id"],
            ),
        )
        results = {
            "protocol_digest": digest(protocol),
            "fold_sizes": fold_sizes,
            "search": search,
            "family_candidates": winners,
            "diagnostic_candidate": diagnostic_candidate,
            "baseline_oof": {
                n: report(train, "y15", p) for n, p in baseline_oof.items()
            },
        }
        np.savez_compressed(
            output / "oof_predictions.npz",
            **oof,
            **{"baseline_" + n: p for n, p in baseline_oof.items()},
        )
        checkpoint("cv_complete", results)
        if stop_after_cv:
            return results
        budget.check("validation")
        validation = construct(load("validation")).reset_index(drop=True)
        if len(validation) != 9112:
            raise ValueError("frozen validation size mismatch")
        VX = validation.loc[:, RAW]
        eligible = np.isfinite(y)
        baseline = BaselineBundle().fit(train)
        counts["baseline_fits"] += 1
        preds, unsupported = baseline.predict(validation)
        baseline_receipt = save_verified(
            baseline,
            validation,
            output / "models/baselines.joblib",
            protocol,
            horizon=15,
        )
        # BaselineBundle.predict returns dictionaries: verify separately in artifact helper.
        artifacts = {"baselines": baseline_receipt}
        models = {}
        validation_reports = {
            n: report(validation, "y15", p, baseline.rates) for n, p in preds.items()
        }
        clips = {}
        for family, candidate in winners.items():
            model = fit(candidate, X.loc[eligible], y[eligible], "final_" + family)
            models[family] = model
            raw = model.predict(VX)
            preds[family], clips[family] = bounded(raw, 15)
            validation_reports[family] = report(
                validation, "y15", preds[family], baseline.rates
            )
            artifacts[family] = save_verified(
                model, VX, output / f"models/{family}.joblib", protocol
            )
        scores = {
            n: validation_reports[n]["customer_weighted"]["mae"]
            for n in cfg["preference"]
        }
        selected = select_candidate(scores, cfg["preference"], cfg["tie_band_minutes"])
        ml_scores = {n: scores[n] for n in winners}
        selected_ml = select_candidate(
            ml_scores, cfg["preference"], cfg["tie_band_minutes"]
        )
        pairs = [(f, b) for f in winners for b in ("queue_state", "workload")]
        pairs += [("queue_state", "workload"), (selected_ml, "mmc")]
        comparisons = {
            f"{a}_minus_{b}": paired(
                validation,
                validation.y15,
                preds[a],
                preds[b],
                cfg["bootstrap_seed"],
                cfg["bootstrap_replicates"],
            )
            for a, b in pairs
        }
        # A single common fully-supported ML/queue/workload cohort accompanies pairwise mathematical cohorts.
        common = np.isfinite(validation.y15.to_numpy(float))
        for n in (*winners, "queue_state", "workload"):
            common &= np.isfinite(preds[n])
        common_table = {
            n: report(validation.loc[common].reset_index(drop=True), "y15", p[common])
            for n, p in preds.items()
            if n in (*winners, "queue_state", "workload")
        }
        results.update(
            validation=validation_reports,
            comparisons=comparisons,
            common_cohort=common_table,
            validation_clipping=clips,
            unsupported=unsupported,
            selected=selected,
            selected_ml=selected_ml,
            selection_scores=scores,
            artifacts=artifacts,
            selection_rule="within .05 min of lowest validation MAE; frozen simplicity order",
            evidence_label="development/selection-influenced; descriptive pointwise intervals",
        )
        np.savez_compressed(output / "validation_predictions.npz", **preds)
        checkpoint("validation_and_artifacts_complete", results)
        secondary = {}
        secondary_predictions = {}
        chosen = winners[selected_ml]
        for target, horizon in (("y5", 5), ("y30", 30), ("known_wait_target", None)):
            yt = train[target].to_numpy(float)
            mask = np.isfinite(yt)
            model = fit(chosen, X.loc[mask], yt[mask], "secondary_" + target)
            p, clip = bounded(model.predict(VX), horizon)
            secondary_predictions[target] = p
            secondary[target] = {
                "metrics": report(validation, target, p),
                "raw_clipping": clip,
                "artifact": save_verified(
                    model, VX, output / f"models/{target}.joblib", protocol, horizon
                ),
            }
        binary_results = {}
        for horizon in cfg["probability_horizons"]:
            name = f"service_within_{horizon}"
            labels = pd.to_numeric(train[name], errors="coerce").to_numpy(
                float, na_value=np.nan
            )
            mask = np.isfinite(labels)
            budget.check(name)
            model = probability_pipeline(labels[mask], cfg["seed"])
            start = time.perf_counter()
            with threadpool_limits(limits=cfg["threads"]):
                model.fit(X.loc[mask], labels[mask])
            timings.append(
                {
                    "stage": name,
                    "seconds": time.perf_counter() - start,
                    "rows": int(mask.sum()),
                }
            )
            counts["estimator_fits"] += 1
            pp = probability(model, VX)
            secondary_predictions[name] = pp
            actual = pd.to_numeric(validation[name], errors="coerce").to_numpy(
                float, na_value=np.nan
            )
            binary_results[name] = {
                "metrics": probability_report(actual, pp),
                "constant_class_fallback": len(np.unique(labels[mask])) == 1,
                "artifact": save_verified(
                    model,
                    VX,
                    output / f"models/{name}.joblib",
                    protocol,
                    horizon,
                    binary=True,
                ),
            }
        results.update(secondary=secondary, probabilities=binary_results)
        np.savez_compressed(
            output / "secondary_predictions.npz", **secondary_predictions
        )
        checkpoint("secondary_complete", results)
        ablations = {}
        learning = {}
        for ablation in cfg["ablations"]:
            prediction = np.full(len(train), np.nan)
            for k in range(cfg["folds"]):
                mask = (fold != k) & eligible
                model = fit(
                    diagnostic_candidate,
                    X.loc[mask],
                    y[mask],
                    f"ablation_{ablation}_{k}",
                    ablation,
                )
                prediction[fold == k] = bounded(model.predict(X.loc[fold == k]), 15)[0]
            ablations[ablation] = report(train, "y15", prediction)
        for fraction in cfg["learning_fractions"]:
            if fraction == 1:
                prediction = oof[diagnostic_candidate["id"]]
            else:
                prediction = np.full(len(train), np.nan)
                for k in range(cfg["folds"]):
                    ids = subset_runs(train.loc[fold != k], fraction, cfg["seed"])
                    mask = (fold != k) & eligible & train.run_id.isin(ids).to_numpy()
                    model = fit(
                        diagnostic_candidate,
                        X.loc[mask],
                        y[mask],
                        f"learning_{fraction}_{k}",
                    )
                    prediction[fold == k] = bounded(
                        model.predict(X.loc[fold == k]), 15
                    )[0]
            learning[str(fraction)] = report(train, "y15", prediction)
        budget.check("interpretability")
        results["diagnostics"] = {
            "ablations": ablations,
            "learning_curves": learning,
            "coefficients": {
                f: coefficients(models[f], X) for f in ("linear", "ridge")
            },
            "permutation": permutation(
                models[selected_ml],
                VX,
                validation.y15,
                cfg["seed"],
                cfg["permutation_repeats"],
            ),
            "residual_time_bands": residuals(
                validation, validation.y15, preds[selected_ml]
            ),
        }
        replay = fit(
            winners[selected_ml],
            X.loc[eligible],
            y[eligible],
            "deterministic_training_replay",
        )
        original = models[selected_ml].predict(VX)
        repeated = replay.predict(VX)
        same = bool(np.array_equal(original, repeated))
        if not same:
            raise AssertionError("seeded training replay mismatch")
        results["training_replay"] = {
            "exact_equal": same,
            "max_absolute_difference": float(np.max(np.abs(original - repeated))),
        }
        timings.append(
            {
                "stage": "inference_latency",
                "models": {n: latency(m, VX) for n, m in models.items()},
            }
        )
        results["experiment_counts"] = counts.copy()
        final_hashes = {name: file_hash(DATASET / name) for name in originals}
        if originals != final_hashes:
            raise AssertionError("frozen dataset changed")
        results["dataset_integrity"] = {
            "before": originals,
            "after": final_hashes,
            "unchanged": True,
        }
        results["complete"] = True
        write_json(output / "results.json", results)
        write_json(output / "result_digest.json", {"sha256": numerical_digest(results)})
        checkpoint(
            "complete",
            {
                "digest": numerical_digest(results),
                "selected": selected,
                "counts": counts,
            },
        )
        return results
    finally:
        done.set()
        monitor.join()
        write_json(
            output / "performance.json",
            {
                "timings": timings,
                "counts": counts,
                "wall_seconds": time.monotonic() - budget.start,
                "sampled_peak_rss_bytes": peak[0],
                "sampling_seconds": 0.05,
                "budget_seconds": cfg["budget_seconds"],
                "prior_attempt_seconds": spent_seconds,
                "cumulative_experiment_seconds": spent_seconds
                + time.monotonic()
                - budget.start,
            },
        )
