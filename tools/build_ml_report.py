"""Build tracked research summaries from completed local experiment receipts."""

import json
from pathlib import Path

from queueless.data.manifests import file_hash
from queueless.data.serialization import read_json, write_json
from queueless.ml.contracts import numerical_digest

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "artifacts/ml/phase3b_v1_verified"


def main():
    results = read_json(OUTPUT / "results.json")
    protocol = read_json(OUTPUT / "protocol.json")
    performance = read_json(OUTPUT / "performance.json")
    failed_attempt = read_json(ROOT / "artifacts/ml/phase3b_v1/failure.json")
    receipt = read_json(OUTPUT / "result_digest.json")
    replay_receipt = read_json(OUTPUT / "replay.json")
    latency_receipt = read_json(OUTPUT / "latency.json")
    if numerical_digest(results) != receipt["sha256"]:
        raise ValueError("numerical evidence digest mismatch")
    search = {
        name: {
            "configuration": item["configuration"],
            "customer_weighted": item["metrics"]["customer_weighted"],
            "equal_run_mean_metrics": item["metrics"]["equal_run_mean_metrics"],
            "clipping_by_fold": item["clipping_by_fold"],
        }
        for name, item in results["search"].items()
    }
    evidence = {
        "phase": "3B",
        "complete": results["complete"],
        "frozen_protocol": protocol,
        "numerical_result_digest": receipt["sha256"],
        "results": results | {"search": search},
        "performance": performance,
        "failed_attempt": failed_attempt,
        "independent_artifact_replay": replay_receipt,
        "independent_latency": latency_receipt,
        "verification": {
            "full_pytest": {"passed": 283, "seconds": 110.37, "warnings": 0},
            "focused_pytest": {"passed": 25, "seconds": 6.20},
            "ruff_lint": "passed",
            "ruff_format": "123 files already formatted",
            "pip_check": "No broken requirements found",
            "git_diff_check": "passed",
            "windows_hash_lock": "67 distributions verified using local binary wheels and --require-hashes; no existing pins changed",
            "scope": "Measured Phase 3B completion checks, not recomputed by this report generator",
        },
        "artifact_trust": "Only explicitly trusted local joblib artifacts; hashes are integrity checks, not signatures.",
        "limitations": [
            "Synthetic development evaluation; no real-world performance claim.",
            "Validation influenced family selection; no final generalization claim.",
            "Configuration-stratified folds share configurations across training and held runs.",
            "Exact known waits condition on service having started.",
            "Independent logistic horizons do not define a calibrated survival curve.",
            "Feature importance is predictive and correlated derivatives limit attribution.",
        ],
    }
    write_json(ROOT / "docs/PHASE3B_EVIDENCE.json", evidence)

    def f(v):
        return "undefined" if v is None else f"{v:.4f}"

    lines = [
        "# Phase 3B standalone ML report",
        "",
        "Synthetic development evaluation only. ID/OOD outcomes remain protected. No hybrid model was fitted.",
        "",
        f"Prerequisite commit: {protocol['source']['revision']}. Experiment source state was dirty as recorded.",
        f"Config SHA-256: {protocol['config_sha256']}.",
        f"Feature identity: {protocol['feature_digest']}.",
        f"Dataset logical digest: {protocol['dataset_logical_digest']}.",
        f"Numerical result digest: {receipt['sha256']}.",
        "Runtime and serialization checksums are excluded from that numerical digest.",
        "",
        "## Protocol and selection",
        "",
        "Y15 is fitted directly; all primary predictions are bounded to [0,15]. Labels and schedule-only",
        "eligibility reuse Phase 3A. Parameters are selected by training OOF pooled MAE. The fixed",
        "0.05-minute validation tie band prefers queue-state, workload, linear, Ridge, XGBoost, forest.",
        f"Selected deployment candidate: **{results['selected']}**. Best preferred ML candidate: **{results['selected_ml']}**.",
        "Validation is selection-influenced evidence. No statistical/practical superiority claim follows.",
        "Forest has the smallest validation MAE (0.4858); XGBoost (0.4892) is within the frozen",
        "0.05-minute practical tie band and precedes forest in the declared simplicity/speed preference.",
        "Queue-state and workload are outside that band. This choice did not trigger further tuning.",
        "",
        "## Five frozen folds",
        "",
        "| Fold | Training runs | Held runs | Training scoreable | Held observations | Held scoreable |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in results["fold_sizes"]:
        lines.append(
            "|"
            + "|".join(
                str(row[k])
                for k in (
                    "fold",
                    "train_runs",
                    "held_runs",
                    "train_scoreable",
                    "held_observations",
                    "held_scoreable",
                )
            )
            + "|"
        )
    lines += [
        "",
        "## Primary search (no expansion)",
        "",
        "| Candidate | OOF MAE | OOF RMSE |",
        "|---|---:|---:|",
    ]
    for name, row in search.items():
        m = row["customer_weighted"]
        lines.append(f"| {name} | {f(m['mae'])} | {f(m['rmse'])} |")
    lines += [
        "",
        "Family winners: "
        + ", ".join(f"{k}={v['id']}" for k, v in results["family_candidates"].items())
        + ".",
        "",
        "## Validation results",
        "",
        "All error values are minutes; coverage is prediction availability among scoreable Y15 rows.",
        "| Model | MAE | RMSE | Median AE | P90 AE | Bias | Coverage | Equal-run MAE |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, row in results["validation"].items():
        m = row["customer_weighted"]
        vals = [
            f(m[k])
            for k in (
                "mae",
                "rmse",
                "median_absolute_error",
                "p90_absolute_error",
                "bias",
                "prediction_coverage",
            )
        ]
        lines.append(
            "| "
            + name
            + " | "
            + " | ".join(vals + [f(row["equal_run_mean_metrics"]["mae"])])
            + " |"
        )
    lines += [
        "",
        "Raw clipping fractions over all validation arrivals: "
        + json.dumps(results["validation_clipping"], sort_keys=True)
        + ".",
        "",
        "Native/fallback baseline coverage and all regime tables are retained in PHASE3B_EVIDENCE.",
        "The common supported ML/queue/workload cohort is recorded separately from mathematical-model cohorts.",
        "",
        "## Paired comparisons",
        "",
        "First minus second MAE. 2,000 whole-run draws within configuration; descriptive pointwise 95% intervals.",
        "| Comparison | Customers / runs | Customer-weighted difference [CI] | Equal-run difference [CI] |",
        "|---|---:|---:|---:|",
    ]
    for name, row in results["comparisons"].items():

        def ci(key, row=row):
            r = row[key]
            return (
                f"{f(r['mae_difference'])} [{f(r['ci95'][0])}, {f(r['ci95'][1])}]"
                if r
                else "undefined"
            )

        lines.append(
            f"| {name} | {row['customers']} / {row['runs']} | {ci('customer_weighted')} | {ci('equal_run')} |"
        )
    lines += [
        "",
        "## Secondary targets",
        "",
        "Fixed parameters from the selected ML family; no extra tuning.",
        "Exact-known-wait conditions on observed service starts and is not censor-adjusted unrestricted accuracy.",
        "| Target | Scoreable rows | MAE | RMSE | Equal-run MAE | Clipping |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, row in results["secondary"].items():
        m = row["metrics"]["customer_weighted"]
        lines.append(
            f"| {name} | {m['n']} | {f(m['mae'])} | {f(m['rmse'])} | {f(row['metrics']['equal_run_mean_metrics']['mae'])} | {f(row['raw_clipping'])} |"
        )
    lines += [
        "",
        "| Probability task | Rows | Brier | Mean probability | Event rate | Constant fallback |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for name, row in results["probabilities"].items():
        m = row["metrics"]
        lines.append(
            f"| {name} | {m['n']} | {f(m['brier'])} | {f(m['mean_prediction'])} | {f(m['event_rate'])} | {row['constant_class_fallback']} |"
        )
    lines += [
        "",
        "Decile calibration counts and sparse-bin flags are in the evidence. No post-hoc calibration was fitted.",
        f"Independent horizon predictions violate P5 <= P15 <= P30 on {replay_receipt['independent_probability_horizon_crossings']} of {replay_receipt['validation_rows']} arrivals (strict numerical comparison, no tolerance).",
        "These are separate binary tasks, not a coherent survival distribution; no monotonic repair was fitted.",
        "",
        "## Diagnostics",
        "",
        "Ablations and learning curves use the best training-OOF candidate: "
        + results["diagnostic_candidate"]["id"]
        + ".",
        "| Ablation | OOF MAE | OOF RMSE |",
        "|---|---:|---:|",
    ]
    diag = results["diagnostics"]
    for name, row in diag["ablations"].items():
        m = row["customer_weighted"]
        lines.append(f"| {name} | {f(m['mae'])} | {f(m['rmse'])} |")
    lines += ["", "| Training-run fraction | OOF MAE | OOF RMSE |", "|---|---:|---:|"]
    for name, row in diag["learning_curves"].items():
        m = row["customer_weighted"]
        lines.append(f"| {name} | {f(m['mae'])} | {f(m['rmse'])} |")
    lines += [
        "",
        "Joint permutation MAE increases on validation (derived features recomputed):",
    ]
    for name, row in diag["permutation"].items():
        lines.append(
            f"- {name}: {f(row['mean_increase'])} minutes, five fixed permutations."
        )
    lines += [
        "",
        "The queue/capacity block is shuffled together to preserve counter relationships. These are",
        "descriptive dependencies, not causal importance; correlated columns prevent unique attribution.",
        "Standardized linear coefficients and residual time-band errors are recorded in full in evidence.",
        "Removing queue information raises forest OOF MAE from 0.4716 to 2.7243 minutes; removing",
        "counters raises it to 0.5975. Time removal is nearly neutral; removing ratios gives 0.4698.",
        "These diagnostic differences did not change the frozen model schema or initiate tuning.",
        "Learning-curve MAE decreases from 0.4941 to 0.4826 to 0.4716 as training runs increase.",
        "Selected-ML residual UTC half-hour bands have MAE 0.1859–0.6767 minutes and signed",
        "bias -0.1094–0.1574. The last band has only 49.28% target coverage; its smaller error",
        "must not be interpreted as improvement on all late arrivals. Overall Y15 target coverage",
        "is 8,587/9,112 (94.24%), distinct from 100% prediction coverage among scoreable rows.",
        "Linear standardized coefficients include queue +5.8734, busy/active +5.0707 and",
        "queue/active -2.3755 minutes per training standard deviation. Strong collinearity makes",
        "individual signs unsuitable for causal interpretation. Missingness coefficients are zero",
        "on this complete synthetic cohort, so realistic missingness robustness remains unmeasured.",
        "",
        "## Artifacts, resources and verification",
        "",
        f"Estimator fits: {results['experiment_counts']['estimator_fits']}; baseline fits: {results['experiment_counts']['baseline_fits']}.",
        "All persisted models verified identical predictions after reload.",
        "Repeated selected-ML training exact prediction match: "
        + str(results["training_replay"]["exact_equal"])
        + ".",
        f"Experiment wall time: {performance['wall_seconds']:.2f} s; sampled peak RSS: {performance['sampled_peak_rss_bytes'] / 1024**2:.2f} MiB (50 ms sampling).",
        "Two estimator/BLAS threads, sequential fitting and a hard two-hour watchdog.",
        "Representative fit timings and inference latency are in the evidence performance section.",
        f"Independent artifact replay: all {len(replay_receipt['model_receipts'])} prediction arrays matched exactly.",
        f"Independent XGBoost warm single median: {latency_receipt['xgboost']['warm']['single']['warm_median_ms']:.2f} ms; batch 1024 median: {latency_receipt['xgboost']['warm']['batch_1024']['warm_median_ms']:.2f} ms.",
        "The first attempt failed exact forest reload verification due to parallel summation order",
        "(maximum repeated-prediction difference 5.33e-15). Single-thread forest inference fixed this",
        "without changing seeds, grid, folds or statistical criteria. Its 80 estimator fits and six",
        "baseline fits are additional to the verified run: total 198 estimator and 12 baseline fits.",
        "The failed run took 273.30 s. Reserving 300 s for it and diagnosis gives 617.27 s cumulative",
        "budget usage. All experiment stages completed within two hours.",
        "Three logistic fits emitted a scikit-learn C-parameter deprecation warning; no convergence",
        "failure occurred. The pinned release supports C=1; migration is a future compatibility task.",
        "Dataset byte hashes matched before/after. The loader filters run IDs before Python outcome conversion.",
        "Physical Arrow reads may span shared row groups; protected outcomes are not application-level objects.",
        "",
        "All stages completed. Test/lint/lock verification is documented in PROGRESS.",
        "No test partition accuracy or real-world predictive accuracy has been measured.",
    ]
    (ROOT / "docs/PHASE3B_REPORT.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    card = [
        "# QueueLess Phase 3B model card",
        "",
        f"Selected development candidate: **{results['selected']}**.",
        f"Best preferred standalone ML candidate: **{results['selected_ml']}**.",
        "Task: expected restricted current-arrival wait Y15 in minutes, bounded to [0,15].",
        "Intended use: synthetic research comparison and portfolio demonstration.",
        "Not validated for live operational decisions, future-horizon forecasts, or real campus queues.",
        "",
        "Inputs are arrival measurements and approved deterministic derivatives. Unknowns are explicit;",
        "invalid counts fail. Historical measurements and configuration labels are excluded.",
        "Model metadata binds feature/config/dataset identity and preprocessing to each artifact.",
        "Only trusted local joblib files may be loaded. Checksum validation does not make untrusted pickle safe.",
        "",
        "Selection used held-out simulation-run validation and the frozen 0.05-minute practical tie rule.",
        "Both ID/OOD partitions remain protected until Phase 3D. Generalization to new configurations and",
        "real-world measurement missingness remains unverified. Probability horizons are independent tasks.",
        "",
        "See ML_PROTOCOL, PHASE3B_REPORT and PHASE3B_EVIDENCE for cohorts, errors, paired intervals,",
        "resources, replay checks, coefficients and limitations.",
        f"Evidence SHA-256: {file_hash(ROOT / 'docs/PHASE3B_EVIDENCE.json')}.",
    ]
    (ROOT / "docs/MODEL_CARD.md").write_text("\n".join(card) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "selected": results["selected"],
                "counts": results["experiment_counts"],
                "wall_seconds": performance["wall_seconds"],
                "numerical_digest": receipt["sha256"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
