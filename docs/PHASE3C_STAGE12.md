# Phase 3C Stages 1–2: frozen residual hybrids

Prerequisite HEAD: `d99ab3c`. Frozen configuration:
`configs/training/phase3c_stage12_v1.json`. Dataset: unchanged `research_v1`;
logical digest `7dfa8cb9631e33303ddaa34c771a9b02540038e6d8d087ed7bd90977d9232e27`.
Input features, 420-run five-fold assignment, seed and selected XGBoost depth-3,
300-round, 0.05 learning-rate candidate come from Phase 3B. No search was added.

For each outer fold, each baseline learns only from outer training runs. Four inner
whole-run folds predict baseline values for their held runs; these predictions form
the residual labels `Y15 - baseline`. The residual XGBoost model fits those labels
with fold-local preprocessing. The baseline is then refitted on all outer training
runs to predict the outer held runs. Final models use five inner folds over all
training runs, then predict validation. Prediction is `clip(baseline + residual,0,15)`;
unsupported baseline rows remain undefined. This nesting prevents a queue-state
customer's own outcome from entering its residual target through the learned baseline.
The workload baseline uses training service durations only.

| Model | Training OOF MAE | Validation MAE | Validation RMSE | Prediction coverage on 8,587 Y15 rows | Raw clipping on supported arrivals |
|---|---:|---:|---:|---:|---:|
| Workload + XGBoost residual | 0.4777 | 0.4928 | 1.1238 | 100% | 28.84% |
| Queue-state + XGBoost residual | 0.4781 | 0.4917 | 1.1210 | 100% | 24.50% |
| Phase 3B standalone XGBoost control | — | 0.4892 | 1.1171 | 100% | 32.54% |

Validation paired customer-weighted MAE differences, first minus second,
2,000 configuration-stratified whole-run bootstrap draws, descriptive pointwise 95% CI:

| Comparison | Difference [95% CI], minutes |
|---|---:|
| Workload residual − standalone XGBoost | +0.00353 [+0.00112,+0.00561] |
| Queue-state residual − standalone XGBoost | +0.00247 [−0.00022,+0.00507] |
| Workload residual − workload baseline | −0.25516 [−0.27035,−0.23872] |
| Queue-state residual − queue-state baseline | −0.17209 [−0.22259,−0.12204] |
| Workload residual − queue-state residual | +0.00106 [−0.00259,+0.00497] |

The hybrids do not establish an improvement over standalone XGBoost. The numerical
differences are small and validation is development evidence. Synthetic data alone
cannot establish real-world accuracy. The restricted target excludes customers with
insufficient follow-up; this is not unrestricted waiting-time accuracy.

Full machine-readable results, exact cohort counts, equal-run intervals, the frozen
protocol and reload receipts are in ignored `artifacts/ml/phase3c_stage12_v1/`.
Both artifacts passed exact reload prediction checks. Focused tests: seven passed.
Ruff on the three new files passed; formatting passed. Full suite is deferred until
Phase 3C completion as requested. No uncertainty or horizon probability model was
implemented. ID/OOD outcomes remain protected.

Reproduction caveat: the Stage 3C protocol receipt's `source_revision` field was
inherited from the Phase 3B control protocol (`cfb7f82`) and is not the actual
Stage 3C base HEAD (`d99ab3c`). The experiment script SHA-256 is
`4f2729847f1cb6da054300d6c19e1a33282a0ee9f8597fbec4772eeac2d1007d`;
the residual module SHA-256 is
`6459148c03dd4dea5d9b2a8589420fbe880c25a1695fefa3a3457ed712a745d`.
This metadata defect should be corrected before a future Phase 3C run. It does not
change the frozen folds, models or measured predictions in this receipt.
