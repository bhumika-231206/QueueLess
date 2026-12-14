# Phase 3C Stage 3: Y15 prediction uncertainty

The Stage 1–2 receipt remains byte-for-byte unchanged. Its incorrect inherited
`source_revision` field is corrected by an append-only ignored sidecar
`artifacts/ml/phase3c_stage12_v1/provenance_correction.json`. That file records the
original receipt SHA-256, verified base commit `d99ab3c92c565f88eabeb2e1cbd1a5970c2403b8`,
and SHA-256 hashes for the Stage 1–2 experiment script and residual module. No model
was retrained to repair metadata. A tracked copy of the correction history is in
`docs/PHASE3C_PROVENANCE_CORRECTION.json`.

Stage 3 uses the frozen `research_v1` training partition and the selected Phase 3B
XGBoost settings. A deterministic seed selects 20% of whole runs within each
scenario configuration for calibration: 84 runs/10,553 scoreable Y15 outcomes.
The interval-associated point model fits only the other 336 runs/42,059 scoreable
outcomes. The original Phase 3B point model and both Stage 1–2 hybrids are untouched.
There is no hyperparameter search or pooled-OOF calibration shortcut.

For each eligible calibration arrival, the nonconformity score is the absolute error
of its clipped Y15 point prediction. The radius is the order statistic at rank
`ceil((n+1)*0.90)` (capped at `n`), here **1.6482 minutes**. Intervals are
`[max(0,p−radius), min(15,p+radius)]`. Their estimand is marginal coverage for an
arrival with an observable restricted Y15 outcome drawn from a comparable mix of
future simulation runs/configurations. Run-stratified splitting prevents customers
from the same run crossing fit/calibration, but customer errors remain dependent
within runs. Ordinary split-conformal finite-sample coverage guarantees require
exchangeability at the scored unit, which is not established here. The observed
validation coverage is descriptive; no OOD, real-world, per-run or conditional
coverage guarantee is claimed. Waiting customers with insufficient 15-minute
follow-up retain missing Y15 and are excluded from coverage denominators.

| Validation regime | Scoreable arrivals | Empirical coverage | Mean width, minutes |
|---|---:|---:|---:|
| Overall | 8,587 | 89.94% | 2.167 |
| Queue empty | 4,467 | 99.08% | 1.833 |
| Queue length 1–2 | 854 | 79.04% | 3.296 |
| Queue length 3+ | 3,266 | 80.28% | 2.329 |
| One operational counter | 530 | 93.21% | 1.972 |
| Two or more counters | 8,057 | 89.72% | 2.180 |

Zero and missing capacity had no scoreable validation rows; their empirical coverage
is undefined, not zero. The queue-state gap shows that marginal coverage masks
material conditional undercoverage. No calibration adjustment was selected from
these development results.

The versioned configuration, run assignments, protocol, trained interval artifact,
checksums, numerical digest and full regime results are in ignored
`artifacts/ml/phase3c_stage3_v1/`. Reloaded interval predictions matched exactly.
Ten focused Stage 3/hybrid tests passed; focused Ruff lint/format and `git diff --check`
passed. The full suite is deferred until Phase 3C completion. No ID/OOD outcomes,
survival probabilities, new dependencies or dataset generation were involved.
