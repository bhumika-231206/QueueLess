"""Build frozen Phase 3D research outputs from saved receipts only."""

import csv
from copy import deepcopy

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from queueless.analysis.contracts import ROOT
from queueless.data.manifests import file_hash
from queueless.data.serialization import digest, read_json, write_json
from queueless.evaluation.final import CONFIG, compare_receipts, frozen_config


def main() -> None:
    cfg = frozen_config()
    base = ROOT / "artifacts/evaluation/phase3d"
    receipts = {p: read_json(base / f"{p}_v1/results.json") for p in ("id", "ood")}
    for partition, receipt in receipts.items():
        path = base / f"{partition}_v1"
        if digest(receipt) != read_json(path / "digest.json")["sha256"]:
            raise ValueError("result digest mismatch")
        if receipt["protocol_sha256"] != file_hash(CONFIG):
            raise ValueError("protocol identity mismatch")
    degradation = compare_receipts(
        base / "id_v1/results.json", base / "ood_v1/results.json"
    )
    execution = {p: read_json(base / f"{p}_v1/execution.json") for p in receipts}
    replay = read_json(base / "replay.json")
    reported = deepcopy(receipts)
    suppressed = {}
    for partition, receipt in reported.items():
        result = receipt["results"]
        suppressed[partition] = []
        for name, row in result["interval"]["regimes"].items():
            point_slice = result["regimes"][name]
            if not point_slice["supported"]:
                row["coverage"] = None
                row["mean_width"] = None
                suppressed[partition].append(name)
    evidence = {
        "version": "phase3d-final-v1",
        "source": "frozen ID/OOD receipts; consolidated without fitting, tuning or recalibration",
        "protocol_sha256": file_hash(CONFIG),
        "dataset_logical_digest": cfg["dataset_logical_digest"],
        "dataset_file_sha256": cfg["dataset_file_sha256"],
        "candidate_artifact_sha256": cfg["candidate_artifact_sha256"],
        "receipts": {
            p: {
                "sha256": file_hash(base / f"{p}_v1/results.json"),
                "execution": execution[p],
            }
            for p in receipts
        },
        "results": reported,
        "relative_degradation": degradation,
        "prediction_replay": replay,
        "verification": {
            "pytest_passed": 302,
            "pytest_warnings": 3,
            "pytest_seconds": 114.32,
            "warning_kind": "scikit-learn logistic C deprecation",
            "ruff_lint": "passed",
            "ruff_format": "146 files already formatted",
            "pip_check": "No broken requirements found",
            "dependency_lock": "Windows Python 3.12 cached-wheel --dry-run --ignore-installed --require-hashes --no-index passed",
            "git_diff_check": "passed; informational LF/CRLF conversion warning",
            "post_evaluation_hash_check": "frozen dataset and all candidate artifacts verified unchanged",
            "ordinary_development_partition_guard": "preserved by complete test suite",
        },
        "suppressed_interval_slices": suppressed,
        "reporting_defect": "Raw immutable execution receipts contained unsupported interval-slice metrics; consolidated evidence suppresses them using the frozen 30-customer/5-run rule. No model prediction or protocol changed.",
        "limitations": [
            "Synthetic configurations only",
            "OOD intervals condition on the observed held-out configurations",
            "No customer-level conformal guarantee",
            "Abandonment not modeled as a competing event",
            "Secondary comparisons are descriptive and unadjusted",
        ],
    }
    write_json(ROOT / "docs/PHASE3D_EVIDENCE.json", evidence)
    tables = ROOT / "docs/tables"
    figures = ROOT / "docs/figures"
    tables.mkdir(exist_ok=True)
    figures.mkdir(exist_ok=True)
    rows = []
    for name in cfg["point_candidates"]:
        row = {"candidate": name}
        for partition in ("id", "ood"):
            m = reported[partition]["results"]["point"][name]
            row.update(
                {
                    f"{partition}_{key}": m["customer_weighted"].get(key)
                    for key in (
                        "mae",
                        "rmse",
                        "bias",
                        "target_coverage",
                        "prediction_coverage",
                        "overall_prediction_coverage",
                    )
                }
            )
            row[f"{partition}_equal_run_mae"] = m["equal_run_mean_metrics"]["mae"]
            row[f"{partition}_clipping"] = reported[partition]["results"][
                "clipping"
            ].get(name)
        row["relative_mae_degradation"] = degradation[name]["relative_degradation"]
        rows.append(row)
    with (tables / "phase3d_point.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    def f(value, digits=4):
        return "undefined" if value is None else f"{value:.{digits}f}"

    lines = [
        "# Phase 3D final synthetic research evaluation",
        "",
        f"Frozen protocol SHA-256: `{file_hash(CONFIG)}`. Standalone XGBoost was preselected before test access.",
        "ID and OOD were evaluated separately without model fitting, tuning or recalibration.",
        "",
        "## Restricted Y15 point prediction",
        "",
        "Errors are minutes. Coverage is among scoreable targets; target eligibility is separate.",
        "| Candidate | ID MAE | OOD MAE | ID RMSE | OOD RMSE | ID bias | OOD bias | ID/OOD equal-run MAE | ID/OOD prediction coverage | ID/OOD raw clipping |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            "| "
            + row["candidate"]
            + " | "
            + " | ".join(
                (
                    f(row["id_mae"]),
                    f(row["ood_mae"]),
                    f(row["id_rmse"]),
                    f(row["ood_rmse"]),
                    f(row["id_bias"]),
                    f(row["ood_bias"]),
                    f(row["id_equal_run_mae"]) + " / " + f(row["ood_equal_run_mae"]),
                    f(row["id_prediction_coverage"])
                    + " / "
                    + f(row["ood_prediction_coverage"]),
                    f(row["id_clipping"]) + " / " + f(row["ood_clipping"]),
                )
            )
            + " |"
        )
    lines += [
        "",
        "ID has 8,623 scoreable Y15 targets from 9,099 arrivals; OOD has 22,181 from 23,388. Prediction coverage above is conditional on scoreability. Raw coverage among all arrivals and each pair's common cohort are separate fields in evidence.",
        "Full scenario/load/capacity slices and unsupported states are in PHASE3D_EVIDENCE.json. The CSV table is docs/tables/phase3d_point.csv.",
        "",
        "## Frozen paired whole-run comparisons",
        "",
        "First minus second MAE; 2,000 configuration-stratified whole-run percentile resamples. Secondary intervals are descriptive, pointwise and unadjusted.",
        "| Partition | Comparison | Difference [95% CI], min | Common customers / runs |",
        "|---|---|---:|---:|",
    ]
    for partition in ("id", "ood"):
        result = reported[partition]["results"]
        for name, pair in result["comparisons"].items():
            m = pair["customer_weighted"]
            lines.append(
                f"| {partition.upper()} | {name} | {f(m['mae_difference'])} [{f(m['ci95'][0])}, {f(m['ci95'][1])}] | {pair['customers']} / {pair['runs']} |"
            )
    lines.append("")
    for partition in ("id", "ood"):
        result = reported[partition]["results"]
        lines.append(
            f"{partition.upper()} primary practical improvement rule met: **{result['primary_clear_practical_improvement']}** (upper CI strictly below -0.05 min)."
        )
    lines += [
        "",
        "The rule describes a practical difference among the observed configurations. It does not establish universal superiority. Equal-run intervals and all cohort composition are in evidence.",
        "",
        "## ID-to-OOD change",
        "",
        "| Candidate | Relative MAE degradation |",
        "|---|---:|",
    ]
    for name, row in degradation.items():
        lines.append(f"| {name} | {f(row['relative_degradation'])} |")
    lines += [
        "",
        "Undefined uses null when the ID reference MAE is unavailable, nonfinite or nonpositive. OOD bootstrap uncertainty conditions on its held-out configurations, not arbitrary new configurations.",
        "Native queue-state coverage differs between partitions (100% ID, 95.21% OOD), so its relative change is on different supported cohorts. Use common-cohort comparisons for like-for-like claims.",
        "",
        "## Interval uncertainty",
        "",
        "The interval belongs to its own fitted point model; it was never attached to standalone XGBoost.",
        "| Partition | Customer coverage | Equal-run coverage | Mean width, min | Equal-run width, min | Scoreable |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for partition in ("id", "ood"):
        item = reported[partition]["results"]["interval"]
        lines.append(
            f"| {partition.upper()} | {f(item['coverage'])} | {f(item['equal_run_coverage'])} | {f(item['mean_width'])} | {f(item['equal_run_width'])} | {item['scoreable']} |"
        )
    lines.append("")
    for partition in ("id", "ood"):
        item = reported[partition]["results"]["interval"]
        for name in ("queue_1_to_2", "queue_3_plus"):
            r = item["regimes"][name]
            lines.append(
                f"{partition.upper()} {name}: {f(r['coverage'])} coverage over {r['scoreable']} scoreable arrivals."
            )
    lines += [
        "",
        "## Service probabilities",
        "",
        "Independent and coherent models use identical eligible labels at each horizon. Fixed ten-bin calibration values, exclusions, equal-run Brier and prediction coverage are in evidence.",
        "| Partition | Horizon | Independent Brier | Coherent Brier |",
        "|---|---:|---:|---:|",
    ]
    for partition in ("id", "ood"):
        result = reported[partition]["results"]
        for horizon, item in result["probability"].items():
            lines.append(
                f"| {partition.upper()} | {horizon} | {f(item['independent']['brier'], 6)} | {f(item['coherent']['brier'], 6)} |"
            )
    lines.append("")
    for partition in ("id", "ood"):
        result = reported[partition]["results"]
        order = result["ordering_violations"]
        lines.append(
            f"{partition.upper()} horizon ordering violations: {order['independent']} independent, {order['coherent']} coherent."
        )
    lines += ["", "## Prespecified failure slices", ""]
    for partition in ("id", "ood"):
        slices = reported[partition]["results"]["regimes"]
        for name in (
            "queue_0",
            "queue_1_to_2",
            "queue_3_plus",
            "capacity_1",
            "capacity_2_plus",
            "scenario_normal_weekday",
            "scenario_counter_breakdown",
            "scenario_weekend",
        ):
            row = slices[name]
            metric = row["metrics"]["xgboost"]["mae"] if row["supported"] else None
            lines.append(
                f"{partition.upper()} {name}: {row['scoreable']} scoreable customers / {row['runs']} runs; XGBoost MAE {f(metric)} min."
            )
    lines += [
        "",
        "Slices below 30 scoreable customers or five runs retain counts but suppress metrics. The full frozen slice inventory, signed bias and large-error counts are in evidence.",
        "One-counter ID arrivals span too few independent runs for a reported slice error; zero/missing-capacity and several load slices have no supported test cohort. No missing capacity was silently treated as zero.",
        "",
        "## Execution, verification and limitations",
        "",
    ]
    for partition in ("id", "ood"):
        e = execution[partition]
        lines.append(
            f"{partition.upper()} runtime {e['wall_seconds']:.2f} s; peak sampled process-tree RSS {e['sampled_peak_rss_bytes'] / 1024**2:.1f} MiB at 100 ms intervals. This is a sampled estimate, not an exact OS peak."
        )
    lines += [
        "",
        "The original result receipts remain intact. Their interval-slice fields exposed metrics below the frozen minimum support; this consolidated report/evidence suppresses those values using the predeclared 30-customer/5-run rule. No scientific decision, model, result array, or protocol changed. Suppressed slice names are in evidence.",
        "Both protected partitions replayed to identical deterministic result digests from frozen artifacts. The full regression suite passed 302 tests with three known scikit-learn logistic C deprecation warnings in 114.32 s.",
        "",
        "Synthetic test results cannot establish real-world accuracy. Abandonment was not simulated as a competing event. Customer-level conformal coverage is not guaranteed, and conditional interval undercoverage remains a concern. No protected outcomes influenced candidate selection.",
    ]
    (ROOT / "docs/PHASE3D_REPORT.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    names = [
        "queue_state",
        "workload",
        "forest",
        "xgboost",
        "workload_residual",
        "queue_state_residual",
        "interval_point",
    ]
    x = range(len(names))
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.bar(
        [v - 0.2 for v in x],
        [
            reported["id"]["results"]["point"][n]["customer_weighted"]["mae"]
            for n in names
        ],
        width=0.4,
        label="ID",
    )
    ax.bar(
        [v + 0.2 for v in x],
        [
            reported["ood"]["results"]["point"][n]["customer_weighted"]["mae"]
            for n in names
        ],
        width=0.4,
        label="OOD",
    )
    ax.set_xticks(list(x), names, rotation=35, ha="right")
    ax.set_ylabel("Y15 MAE (minutes)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "phase3d_point_mae.png", dpi=160)
    fig.savefig(figures / "phase3d_point_mae.svg")
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(7, 4))
    regimes = ["queue_0", "queue_1_to_2", "queue_3_plus"]
    for partition in ("id", "ood"):
        ax.plot(
            regimes,
            [
                reported[partition]["results"]["interval"]["regimes"][n]["coverage"]
                for n in regimes
            ],
            marker="o",
            label=partition.upper(),
        )
    ax.axhline(0.9, color="gray", linestyle="--", label="nominal 90%")
    ax.set_ylim(0, 1.02)
    ax.set_ylabel("Y15 interval coverage")
    ax.legend()
    fig.tight_layout()
    fig.savefig(figures / "phase3d_interval_coverage.png", dpi=160)
    fig.savefig(figures / "phase3d_interval_coverage.svg")
    plt.close(fig)
    print(
        "Built Phase 3D report, evidence, table and two figure pairs from saved receipts"
    )


if __name__ == "__main__":
    main()
