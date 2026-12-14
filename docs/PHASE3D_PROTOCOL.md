# Phase 3D frozen final evaluation protocol (implementation only)

Base commit: `f30c2abac5881c59249d25bef2577ce35ae3dd96`.
Config: `configs/evaluation/phase3d_v1.json`, SHA-256
`8486aced37f4eb2ce18497f32871e29f3b8b0b8951d4493b1a1e1c5ae1547ff9`.
The evaluator rejects any altered config. The config freezes the research_v1
logical digest, manifest/CSV/Parquet/split SHA-256 hashes, all ten candidate
artifact hashes, partition sizes, comparisons, seed, metric names and slices.
Hashing protected Parquet bytes verifies identity without decoding outcomes.

Standalone XGBoost is the preselected current-arrival Y15 candidate. The primary
endpoint is customer-weighted MAE; equal-run MAE is a secondary robustness endpoint.
The primary paired difference is XGBoost minus queue-state on the intersection of
scoreable Y15 and finite predictions. Use 2,000 configuration-stratified whole-run
bootstrap resamples (seed `2026121502`), separately for ID and OOD. A clear practical
improvement requires the upper percentile-95% CI bound to be strictly below
`-0.05` minutes. Report point estimates and CIs even if that rule fails.
All other fixed comparisons are descriptive, pointwise and not multiplicity-adjusted.
The OOD bootstrap describes variation among runs in its observed held-out
configurations, not generalization to every new configuration.

ID is 9,099 observations/70 runs; OOD is 23,388/140. Report partitions separately.
Reuse Phase 3A restricted Y15 and horizon eligibility, preserve censored/unknown
exclusions and never score censor lower bounds as exact waits. For all point
candidates report customer and equal-run MAE, RMSE, signed bias, target eligibility,
raw prediction coverage, coverage among scoreable rows and raw clipping when
available. Native baseline coverage is separate from fallback estimates. Slices:
queue 0/1–2/3+, operational capacity 0/1/2+/missing, seven scenario families and
frozen load bands. Retain counts but suppress slice metrics with fewer than 30
scoreable customers or five independent runs. Count errors above five minutes;
report large-error and bias patterns
without adapting models. Relative ID-to-OOD degradation is `null` if ID reference
error is zero, negative, nonfinite or unavailable; otherwise `(OOD-ID)/ID`.

The interval-associated point model is evaluated with its own saved interval;
its bounds must never be attached to the Phase 3B XGBoost point model. Report
customer/equal-run coverage and width, conditional coverage and nonempty queues.
Compare independent versus coherent service probabilities at 5/15/30 minutes
on identical eligible rows: customer/equal-run Brier, ten fixed calibration bins,
coverage/exclusions and horizon ordering. Do not recalibrate or refit.

The dedicated `queueless.evaluation.final_cli` path can open protected outcomes, with the
`evaluate` command, partition, new output directory and
`--authorized-test-execution` flag after separate user authorization. Its
`verify` command checks hashes without decoding outcomes. Ordinary analysis and
ML loaders continue rejecting ID/OOD. Use trusted local artifacts only; SHA-256
checks are integrity checks, not signatures or pickle safety guarantees.

Upon later execution, write separate deterministic receipts under ignored
`artifacts/evaluation/phase3d/`, then a final report/evidence JSON and model card.
Require exact hash checks, cohort/slice denominators, deterministic replay, full
pytest, Ruff, `pip check`, lock and Git whitespace checks. No actual ID/OOD outcome
evaluation has occurred in this protocol-only step.
