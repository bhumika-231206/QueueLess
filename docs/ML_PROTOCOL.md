# Phase 3B frozen experiment protocol

Authorization: standalone ML only, prerequisite commit cfb7f82. Phase 3A target semantics
and baseline evidence remain historical and unchanged. Freeze the config and metadata-only
fold assignments in an immutable experiment directory before fitting. The primary target is
Y15; schedule eligibility and scoreable outcome flags remain separate. ID/OOD outcomes
must not reach Python observation/training objects.

Five grouped folds balance each training configuration across folds, seed 2026121403.
The 15 fixed candidate specifications in configs/training/phase3b_v1.json produce 75
primary fits. Every imputer, scaler, estimator and baseline summary fits inside its fold.
Select each family's parameters by pooled OOF MAE, breaking exact ties by candidate ID.
Refit four candidates on all eligible training rows, then evaluate validation.

Selection uses validation MAE with a 0.05-minute practical tie band from the best score.
Within the band use this frozen simplicity preference: queue-state, workload, linear,
ridge, XGBoost, forest. The ordering is an a priori deployment-complexity preference;
measured latency is reported separately. Baselines can win. Validation is development
and selection-influenced evidence, never final generalization evidence.

Features: queue, active, busy, idle=active-busy, UTC time sin/cos, queue/active,
busy/active; missingness flags for every derived numeric column; zero-capacity flag.
Invalid states fail. Ratios at zero/missing capacity remain missing; imputation is
fold-local median (all-missing training columns become zero with explicit indicators).
Linear/Ridge/logistic use fold-local scaling. No historical columns, identifiers,
scenario labels, targets, follow-up, simulator parameters or mathematical predictions
enter standalone model inputs. Identifiers remain grouping metadata only.

Fit restricted regressors directly on restricted targets; bound output to [0,tau].
Report raw clipping frequency over all predicted arrival rows. Exact-known-wait uses
nonnegative outputs without a horizon cap; its evaluation conditions on service having
started. After validation selection, the best ML family's fixed primary parameters are
reused without tuning for Y5, Y30 and exact-known-wait. This may differ from the
deployment winner if a baseline is selected. Three logistic regressions (C=1, 2000
iteration cap) predict service within 5/15/30. A one-class training label set uses
DummyClassifier prior and returns the observed class probability safely.

Primary comparisons: each family vs queue-state; each family vs workload; queue-state
vs workload; best selected ML family vs supported M/M/c. Bootstrap 2000 whole-run
draws within configuration, seed 2026121502. Compute customer-weighted MAE differences
from resampled run error sums/counts and equal-run differences from run means. Use
identical supported/scoreable rows in each pair; publish cohort composition, native
coverage and fallback coverage. Intervals are descriptive, pointwise and selection-
influenced. Secondary hypotheses are exploratory. No superiority claim is predeclared.

Report five regression errors (MAE, RMSE, median/P90 absolute error, signed bias),
coverage and equal-run averages of each per-run metric, named explicitly. Regimes
retain Phase 3A queue bins and pooled-training-rate load bins, with zero capacity and
missing-state categories. Binary reports include Brier and fixed decile calibration
counts/means; bins with fewer than 30 observations are marked sparse.

Diagnostics are fixed: standardized linear coefficients; five joint permutations of
queue+active+busy and of time, with derived features recomputed; four ablations removing
queue (and its ratio), counters (and all capacity derivatives), time, or ratios. Joint
permutation preserves raw counter relationships. Diagnostics are predictive dependence,
not causal effects. Correlated derivatives limit coefficient/importance interpretation.
Ablations and 25/50/100% run learning curves use training CV and its best OOF candidate;
100% reuses OOF predictions. Each subsample preserves configurations and whole runs.
Validation diagnostics never initiate new tuning.

Resource order: 2 representative fits, primary CV, family refits/validation/artifacts,
secondary tasks, diagnostics. Two estimator/BLAS threads; folds/search sequential.
Hard two-hour worker timeout plus stage checks; retain checkpoint and declare unfinished
stages if exhausted. Expected fits: 2 representative + 75 primary + 4 full + 3 secondary
+ 3 logistic + 20 ablation + 10 additional learning + 1 training replay = 118.
Baseline fits: five fold-local plus one full training. No search expansion.

Artifacts contain complete preprocessing and models, input feature identity, config,
dataset hashes, fold mapping, code revision/dirty state and environment. Joblib loading
requires explicit trusted-local authorization and checksum verification. Also save
native XGBoost UBJ. Verify predictions after every save/reload, repeat selected ML
training, and compute deterministic numerical digests excluding runtime and artifact
serialization checksums. No cross-platform bitwise reproducibility is asserted.

Technical correction before the verified run: two-thread forest prediction sums varied
by up to 5.33e-15 across repeated inference and caused the exact reload check to fail.
Forest fitting still uses two threads; prediction now sums trees with one thread.
The grid, seeds, folds, target and selection rules are unchanged. The failed attempt
is retained. Its 273.297 seconds plus diagnostic overhead are covered by reserving
300 seconds from the verified run's two-hour budget.

## Phase 3C frozen extensions

Stage 1–2 uses the Phase 3B XGBoost candidate, existing arrival features and whole-run
folds to fit workload and queue-state residual corrections. Learned baseline residual
targets use inner whole-run cross-fitting within each outer training fold. Validation
selects no new model: standalone XGBoost remains the development candidate; both
hybrids are retained as frozen Phase 3D candidates. The original Stage 1–2 receipt
has an append-only provenance correction recording the actual base commit and source
hashes without retraining.

Stage 3 uses a separate deterministic configuration-stratified 80/20 run split for
a nominal 90% restricted-Y15 interval. Its point model excludes calibration runs;
calibration uses only scoreable restricted targets and absolute errors. The finite
customer-level conformal guarantee is not established under within-run dependence.

Stage 4 fits three conditional logistic hazards on training-only risk sets for
`[0,5]`, `(5,15]` and `(15,30]` minutes. An event or confirmed wait through the
right endpoint is required; abandonment and unknown outcomes are excluded. Hazards
compose into monotone cumulative service probabilities. Phase 3B independent
logistic artifacts remain unchanged controls. See PHASE3C_REPORT and its evidence
for measured validation performance, calibration, limits and artifact identities.
