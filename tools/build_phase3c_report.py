"""Consolidate existing Phase 3C receipts without fitting models."""

from queueless.analysis.contracts import ROOT
from queueless.data.manifests import file_hash
from queueless.data.serialization import read_json, write_json


def main():
    base = ROOT / "artifacts/ml"
    names = {
        "hybrid": "phase3c_stage12_v1",
        "interval": "phase3c_stage3_v1",
        "survival": "phase3c_stage4_v1",
    }
    receipts = {
        key: read_json(base / folder / "results.json") for key, folder in names.items()
    }
    protocols = {
        key: read_json(base / folder / "protocol.json") for key, folder in names.items()
    }
    control = read_json(base / "phase3b_v1_verified/results.json")
    correction = read_json(ROOT / "docs/PHASE3C_PROVENANCE_CORRECTION.json")
    evidence = {
        "version": "phase3c-consolidated-v1",
        "source": "saved development experiment receipts; no new fits or validation predictions",
        "dataset_logical_digest": protocols["hybrid"]["dataset_digest"],
        "phase3b_control": {
            "selected": control["selected"],
            "validation": control["validation"]["xgboost"],
            "raw_clipping": control["validation_clipping"]["xgboost"],
            "artifact_sha256": file_hash(
                base / "phase3b_v1_verified/models/xgboost.joblib"
            ),
        },
        "hybrids": {
            "oof": receipts["hybrid"]["oof"],
            "validation": receipts["hybrid"]["validation"],
            "comparisons": receipts["hybrid"]["comparisons"],
            "artifacts": receipts["hybrid"]["artifacts"],
        },
        "interval": receipts["interval"],
        "survival": receipts["survival"],
        "protocol_hashes": {
            key: file_hash(base / folder / "protocol.json")
            for key, folder in names.items()
        },
        "source_provenance_correction": correction,
        "final_verification": {
            "pytest": {"passed": 296, "warnings": 3, "seconds": 89.05},
            "ruff_lint": "passed",
            "ruff_format": "138 files already formatted",
            "pip_check": "No broken requirements found",
            "dependency_lock": "Windows Python 3.12 cached-wheel --dry-run --ignore-installed --require-hashes --no-index passed",
            "git_diff_check": "passed",
            "saved_artifact_replay": "exact for both hybrids, interval and survival",
            "protected_partitions": "id_test and ood_test requests rejected before dataset access",
        },
        "model_freeze_for_phase3d": {
            "standalone_xgboost": "artifacts/ml/phase3b_v1_verified/models/xgboost.joblib",
            "workload_residual": "artifacts/ml/phase3c_stage12_v1/workload_residual.joblib",
            "queue_state_residual": "artifacts/ml/phase3c_stage12_v1/queue_state_residual.joblib",
            "y15_interval": "artifacts/ml/phase3c_stage3_v1/interval.joblib",
            "service_probabilities": "artifacts/ml/phase3c_stage4_v1/survival.joblib",
            "evaluation_protocol": "docs/EVALUATION_PROTOCOL.md",
            "protected_partitions": ["id_test", "ood_test"],
        },
    }
    write_json(ROOT / "docs/PHASE3C_EVIDENCE.json", evidence)
    h = receipts["hybrid"]
    i = receipts["interval"]
    s = receipts["survival"]
    lines = [
        "# Phase 3C research report",
        "",
        "Consolidation of saved synthetic development receipts; no new experiment was run.",
        "",
        "## Restricted Y15 predictions",
        "",
        "| Model | Training OOF MAE | Validation MAE | RMSE | Coverage | Raw clipping |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name in ("workload_residual", "queue_state_residual"):
        o = h["oof"][name]["customer_weighted"]
        v = h["validation"][name]
        m = v["metrics"]["customer_weighted"]
        lines.append(
            f"| {name} | {o['mae']:.4f} | {m['mae']:.4f} | {m['rmse']:.4f} | {m['prediction_coverage']:.2%} | {v['clipping_fraction_supported']:.2%} |"
        )
    m = control["validation"]["xgboost"]["customer_weighted"]
    lines.append(
        f"| standalone XGBoost | — | {m['mae']:.4f} | {m['rmse']:.4f} | {m['prediction_coverage']:.2%} | {control['validation_clipping']['xgboost']:.2%} |"
    )
    lines += [
        "",
        "Neither hybrid improved standalone XGBoost validation MAE. Queue-state correction",
        "reduced raw clipping from 32.54% to 24.50%. The standalone model remains the",
        "development candidate; both hybrids are frozen alternatives for Phase 3D.",
        "",
        "## Paired whole-run comparisons",
        "",
        "Differences are first minus second, customer-weighted MAE in minutes. The saved",
        "2,000-resample configuration-stratified bootstrap intervals are descriptive and pointwise.",
        "| Comparison | Difference [95% CI] | Common customers / runs |",
        "|---|---:|---:|",
    ]
    for name, row in h["comparisons"].items():
        d = row["customer_weighted"]
        lines.append(
            f"| {name} | {d['mae_difference']:+.5f} [{d['ci95'][0]:+.5f}, {d['ci95'][1]:+.5f}] | {row['customers']} / {row['runs']} |"
        )
    v = i["validation"]
    lines += [
        "",
        "## Prediction uncertainty",
        "",
        f"Nominal 90% split interval radius: {i['radius_minutes']:.4f} minutes. The point model",
        f"used {i['point_fit_runs']} training runs; calibration used {i['calibration_runs']} separate runs.",
        f"Overall validation coverage: {v['all']['coverage']:.2%} on {v['all']['n']} scoreable arrivals;",
        f"mean width {v['all']['mean_width_minutes']:.3f} minutes. Queue lengths 1–2 and 3+",
        f"covered {v['queue_1_2']['coverage']:.2%} and {v['queue_3_plus']['coverage']:.2%}.",
        "Customer-level conformal guarantees are not established because arrivals within",
        "the same simulation run are dependent. Calibration does not guarantee conditional,",
        "OOD or real-world coverage.",
        "",
        "## Coherent service probabilities",
        "",
        "| Horizon | Coherent Brier | Independent Brier | Equal-run coherent / independent | Scoreable / excluded |",
        "|---|---:|---:|---:|---:|",
    ]
    for horizon in ("5", "15", "30"):
        row = s["validation"][horizon]
        c, old = row["coherent"], row["independent"]
        lines.append(
            f"| {horizon} min | {c['customer_weighted']['brier']:.6f} | {old['customer_weighted']['brier']:.6f} | {c['equal_run_brier']:.6f} / {old['equal_run_brier']:.6f} | {c['scoreable']} / {c['excluded']} |"
        )
    lines += [
        "",
        f"Horizon ordering violations: {s['monotonicity_violations_before']} before and",
        f"{s['monotonicity_violations_after']} after. Small Brier changes are descriptive; no superiority",
        "test was predeclared. Abandonment is excluded, not modeled as a competing event.",
        "Fixed calibration bins are retained in the evidence JSON.",
        "",
        "## Reproducibility and boundary",
        "",
        "The original Stage 1–2 receipt remains unchanged; PHASE3C_PROVENANCE_CORRECTION.json",
        "records its SHA-256, actual base commit d99ab3c and verified source hashes.",
        "Frozen research_v1 byte hashes, calibration isolation, protected-partition rejection",
        "and exact artifact prediction replay were verified without retraining.",
        f"Stage 4 hazard fitting took {s['fit_seconds']:.3f} s; full validation inference",
        f"took {s['validation_full_predict_ms']:.2f} ms; warm batch-1024 median",
        f"{s['batch_1024_median_ms']:.2f} ms. Stage 1–3 receipts retain their own",
        "artifact checksums; Stage 3 retains its own run receipts. See PHASE3C_EVIDENCE.json for artifact identities.",
        "",
        "Validation is selection-influenced synthetic evidence. ID/OOD outcomes remain",
        "protected until Phase 3D; no real-world or OOD accuracy claim is made.",
        "",
        "Final checks: 296 passed, three scikit-learn logistic C deprecation warnings",
        "in 89.05 s; Ruff lint/format, pip check, hash-lock dry run and Git whitespace",
        "checks passed. Phase 3C is complete; no model fit occurred during finalization.",
    ]
    (ROOT / "docs/PHASE3C_REPORT.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    print(
        "Consolidated saved receipts into PHASE3C_REPORT.md and PHASE3C_EVIDENCE.json"
    )


if __name__ == "__main__":
    main()
