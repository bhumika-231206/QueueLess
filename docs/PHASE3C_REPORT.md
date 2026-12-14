# Phase 3C research report

Consolidation of saved synthetic development receipts; no new experiment was run.

## Restricted Y15 predictions

| Model | Training OOF MAE | Validation MAE | RMSE | Coverage | Raw clipping |
|---|---:|---:|---:|---:|---:|
| workload_residual | 0.4777 | 0.4928 | 1.1238 | 100.00% | 28.84% |
| queue_state_residual | 0.4781 | 0.4917 | 1.1210 | 100.00% | 24.50% |
| standalone XGBoost | — | 0.4892 | 1.1171 | 100.00% | 32.54% |

Neither hybrid improved standalone XGBoost validation MAE. Queue-state correction
reduced raw clipping from 32.54% to 24.50%. The standalone model remains the
development candidate; both hybrids are frozen alternatives for Phase 3D.

## Paired whole-run comparisons

Differences are first minus second, customer-weighted MAE in minutes. The saved
2,000-resample configuration-stratified bootstrap intervals are descriptive and pointwise.
| Comparison | Difference [95% CI] | Common customers / runs |
|---|---:|---:|
| workload_residual_minus_xgboost | +0.00353 [+0.00112, +0.00561] | 8587 / 70 |
| workload_residual_minus_workload | -0.25516 [-0.27035, -0.23872] | 8587 / 70 |
| queue_state_residual_minus_xgboost | +0.00247 [-0.00022, +0.00507] | 8587 / 70 |
| queue_state_residual_minus_queue_state | -0.17209 [-0.22259, -0.12204] | 8587 / 70 |
| workload_residual_minus_queue_state_residual | +0.00106 [-0.00259, +0.00497] | 8587 / 70 |

## Prediction uncertainty

Nominal 90% split interval radius: 1.6482 minutes. The point model
used 336 training runs; calibration used 84 separate runs.
Overall validation coverage: 89.94% on 8587 scoreable arrivals;
mean width 2.167 minutes. Queue lengths 1–2 and 3+
covered 79.04% and 80.28%.
Customer-level conformal guarantees are not established because arrivals within
the same simulation run are dependent. Calibration does not guarantee conditional,
OOD or real-world coverage.

## Coherent service probabilities

| Horizon | Coherent Brier | Independent Brier | Equal-run coherent / independent | Scoreable / excluded |
|---|---:|---:|---:|---:|
| 5 min | 0.023669 | 0.023669 | 0.020547 / 0.020547 | 8928 / 184 |
| 15 min | 0.019099 | 0.019234 | 0.014611 / 0.014695 | 8587 / 525 |
| 30 min | 0.018484 | 0.018767 | 0.013493 / 0.013670 | 8077 / 1035 |

Horizon ordering violations: 3256 before and
0 after. Small Brier changes are descriptive; no superiority
test was predeclared. Abandonment is excluded, not modeled as a competing event.
Fixed calibration bins are retained in the evidence JSON.

## Reproducibility and boundary

The original Stage 1–2 receipt remains unchanged; PHASE3C_PROVENANCE_CORRECTION.json
records its SHA-256, actual base commit d99ab3c and verified source hashes.
Frozen research_v1 byte hashes, calibration isolation, protected-partition rejection
and exact artifact prediction replay were verified without retraining.
Stage 4 hazard fitting took 0.351 s; full validation inference
took 29.11 ms; warm batch-1024 median
20.92 ms. Stage 1–3 receipts retain their own
artifact checksums; Stage 3 retains its own run receipts. See PHASE3C_EVIDENCE.json for artifact identities.

Validation is selection-influenced synthetic evidence. ID/OOD outcomes remain
protected until Phase 3D; no real-world or OOD accuracy claim is made.

Final checks: 296 passed, three scikit-learn logistic C deprecation warnings
in 89.05 s; Ruff lint/format, pip check, hash-lock dry run and Git whitespace
checks passed. Phase 3C is complete; no model fit occurred during finalization.
