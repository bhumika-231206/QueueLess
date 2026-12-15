# QueueLess project plan

## Objective and scope

Build a predictive queue intelligence portfolio project: waiting-time forecasts,
crowd estimates, optimal visiting-time recommendations, and operational analytics.
The research objective is to test whether a hybrid of queueing theory and ML can
outperform analytical and standalone ML baselines. No improvement is presumed.

Phases 0, 1A, 1B, 1C, 2, and 3A are complete. Phase 3A implements the frozen
current-arrival target, mathematical baselines and train/validation evaluation
infrastructure. Standalone ML and hybrid models, test partition use before Phase 3D,
APIs, frontend, abandonment simulation, Node.js, paid APIs, Codespaces, commits, and
pushes remain outside this phase.

## Phases and acceptance criteria

| Phase | Deliverable | Completion evidence |
| --- | --- | --- |
| 0: Foundation | Documentation, package, tooling, smoke test | Existing venv works; editable import, pytest, Ruff and dependency checks pass; actual versions and outcomes recorded |
| 1A: Contracts and design | Typed schema, validation, provenance, feature allowlist, engine specification | Domain/collection tests, stable fingerprints, documented censoring/abandonment and horizon semantics |
| 1B: Simulation engine | SimPy execution using approved contracts | Seeded independent replications, event/FIFO invariants, warm-up and closing policies verified before research data generation |
| 1C: Dataset engineering | Strict CSV/Parquet bundles, manifests, fixed splits and approved pilot | Round-trip and repeat equality, structural quality, measured resource report and preserved tests |
| 2: Scientific EDA | Training-only distributions, queueing regimes, censoring, hypotheses and feature audit | Frozen protocol, cluster uncertainty, clean-kernel notebooks, figures and protected test sets |
| 3: ML and hybrid research | Features, standalone ML, residual hybrid, evaluation | Leakage-safe splits, comparable information, held-out results with variability and reproducible artifacts |
| 4: Backend | FastAPI, SQLite, forecast/recommendation services | Contract and integration tests; versioned inference; freshness and uncertainty handling |
| 5: Frontend | React/Tailwind user and business views | Accessible views communicate forecasts, uncertainty, freshness, and unavailable data honestly |
| 6: Delivery and pilot | CI, Docker, operational checks, campus cafeteria pilot | Reproducible checks; approved privacy-conscious collection; real-world evaluation reported separately |

Later phases require separate authorization. Introduce each dependency only when
needed. Phase 1B permits in-memory validation runs, not bulk research dataset generation.

## Prediction and observation definitions

- Primary target: waiting time from arrival until service starts, in minutes.
  Service duration and total visit duration are separate quantities.
- Distinguish an estimate for an arrival now from a forecast for a future arrival;
  record prediction timestamp, target timestamp, horizon, and available information.
- Define crowd categories using observed queue length or occupancy relative to
  capacity; select and document thresholds before evaluating classification.
- Future records should use anonymous counts, staffing, durations, and appropriate
  time buckets. Names, phone numbers, facial identities, persistent device IDs,
  and other personally identifiable information must not be required.
- Record source type (`synthetic` or `real`), schema version, units, time zone,
  collection/generation time, and data quality. Use timezone-aware timestamps.
- Schema 1.0.0 uses aware UTC internally. Separate completed service waits,
  right-censored waits, abandonment, and unknown outcomes; never label abandonment
  duration as a completed waiting-time target or replace missing counts with zero.
- Define current-arrival and 15/30/60-minute-ahead tasks separately. Future realized
  queue length and staffing cannot leak into earlier predictors; planned staffing
  and genuinely available past measurements have distinct semantics.

## Experimental protocol

Compare historical/time-of-week, analytical queueing, standalone ML, and hybrid
baselines. The initial hybrid candidate is an analytical wait estimate plus an ML
residual correction. Specify nonnegative-output handling before evaluation and
apply it consistently; record any clamping and its effect.

All approaches must use comparable information and identical evaluation windows.
Estimate arrival/service rates from past observations only. Fit feature transforms
on training data alone. Use chronological train/validation/test splits; tune models,
thresholds, and interval calibration without inspecting the final test set.
Avoid overlapping-window leakage with suitable gaps. Keep complete simulation
replications/scenarios separated where needed to avoid sharing correlated events.
Hold out demand regimes and scenarios to assess generalization.

Primary metric: MAE in minutes. Secondary metrics: RMSE, upper-tail absolute error,
and errors by load regime, horizon, and staffing scenario. Report variability and
paired comparisons across independent runs; use time-aware/block methods for
correlated observations rather than treating each event as independent evidence.
Report failed scenarios, exclusions, sample sizes, and non-improving results.

Document analytical assumptions: stationary M/M/c models require suitable arrival
and service distributions and utilization rho = lambda / (c * mu) < 1. At or above
one, do not report a finite steady-state wait. Finite-horizon simulation can still
describe transient behavior. Vary arrival/service distributions, staffing, demand
surges, and service discipline to avoid favoring the theory-derived hybrid by
construction. Ablations should show the contribution of theory features/correction.

## Reproducibility and seed management

Phase 0 records the installed environment in PROGRESS; version ranges are not a
fully reproducible dependency lock. Phase 1A adds no dependencies. Establish a lock
before substantive experiments and preserve actual environment inventories.

Future experiments will record a master seed in versioned configuration. Derive
independent child seeds for scenario generation, each replication, data splitting,
and each stochastic estimator, using NumPy SeedSequence when NumPy is introduced.
Pass generators explicitly rather than depending on global random state. Control
Python random and estimator `random_state` where applicable; a SimPy process must
receive its stochastic draws from managed generators.

Use a predefined suite of seeds, never cherry-pick successful runs, and pair models
on the same evaluation data. Record master/child seeds, configuration, dataset
hash/provenance, code revision and dirty status, Python/dependency versions,
hardware, thread settings, and model parameters. Seeds alone do not guarantee
bitwise reproducibility across platforms or parallel numerical implementations.

## Future uncertainty and freshness

Support prediction intervals with documented nominal coverage, measured empirical
coverage and width, and calibration by horizon/load regime. Use a separate
calibration window; reassess calibration under temporal drift. If crowd estimates
are probabilistic, assess probability calibration as well. Do not confuse a
prediction interval for an individual wait with a confidence interval for mean
model performance, or present an arbitrary confidence score as calibrated.

Expose observation time, prediction-generation time, data age, horizon, and model
version. Define stale/missing-data thresholds and fallback behavior before serving
predictions. Visiting-time recommendations must respect opening hours, staffing,
freshness, and uncertainty. None of these capabilities is implemented in Phase 0.

## Campus cafeteria pilot (future)

Obtain campus/operator permission and agree on collection scope before a pilot.
Collect anonymous queue counts, staffing, and aggregate/minimally precise wait and
service durations across varied time windows. Do not require camera identification
or personal identifiers. Assess re-identification risks from precise timestamps;
define restricted access, retention/deletion, and allowed aggregated publication.

Define the measurement protocol, missingness policy, sample coverage, target, and
evaluation windows before collection. Start with shadow predictions that do not
influence visitor behavior. Evaluate on future held-out days and report coverage
of peak/off-peak conditions, measurement error, drift, accuracy, and interval
calibration. Keep simulated benchmark results and real-world pilot results in
separate tables. A small single-site pilot does not establish general performance.

## Risks and safeguards

| Risk | Safeguard |
| --- | --- |
| Simulator favors hybrid assumptions | Varied distributions and out-of-distribution scenarios; transparent limitations |
| Temporal leakage | Past-only features, chronological splits, training-only transforms |
| Invalid steady-state calculations | Explicit analytical validity checks and unstable-regime handling |
| Synthetic-to-real gap | Separate claims and future held-out campus validation |
| Ambiguous labels/units | Versioned data contracts before generation |
| Misleading recommendations | Opening-hour/staffing constraints, intervals, freshness and fallbacks |
| Windows compatibility/dependency drift | Incremental installation, tested inventory, later lock and CI |
| Scope growth | Phase gates and one demonstrable slice at a time |
| Sensitive data or artifacts in Git | Minimal anonymous collection, targeted ignores, diff review |
| SQLite concurrency or migration limits | Isolated storage adapters, explicit migration and load testing later |

## Phase 0 acceptance checklist

- Foundation files and minimal package/test exist and agree on scope.
- Existing virtual environment is preserved; .venv remains ignored.
- Editable installation, pytest, Ruff, and dependency checks pass.
- Actual installed versions and verification outcomes are recorded.
- Privacy, seeds, uncertainty, model independence, and pilot protocol are documented.
- No future-phase functionality or experimental results are claimed.

## Phase 1A acceptance criteria

- Frozen typed contracts validate required fields, counts, timestamps, outcomes,
  scenarios, metadata, and cross-record references without silent repair.
- Schema 1.0.0 distinguishes service completion, censoring, abandonment, and unknown
  outcomes. Abandonment duration never becomes a completed waiting-time target.
- Current-arrival extraction excludes outcomes and rejects earlier forecast origins;
  15/30/60-minute availability requirements are documented separately.
- Canonical JSON/SHA-256 configuration fingerprints are stable across process hash
  seeds and sensitive to meaningful configuration changes.
- Unit tests cover ordinary, boundary, and invalid cases; actual pytest/Ruff results
  and the unchanged dependency inventory are recorded in PROGRESS.
- DATA_DICTIONARY and SIMULATION_DESIGN specify privacy, counter states, seeds,
  independent runs, warm-up, closing, future patience models, and research limitations.
- No engine, dataset generation, forecasting model, API, or frontend is implemented.

Phase 1B was separately authorized after Phase 1A completion. Contracts alone are a
prerequisite, not evidence of engine correctness or real-world predictive accuracy.

## Phase 1B acceptance and next boundary

QueueSim now implements all seven scenario profiles, piecewise arrivals, three service
distributions, shared FIFO, non-preemptive counter outages, bounded drain/censor
policies, warm-up cohorts, metrics, invariant guards, and a CLI. Actual validation:
183 tests passed, including 32 base and 32 doubled-warm-up M/M/1 runs and Little's-law
checks under predeclared criteria. See SIMULATION_VALIDATION for measured values.

The exact Windows/Python 3.12 dependency lock is verified. Summary mode avoids large
retained event traces; measured performance/memory limits are recorded. No benchmark
was rerolled or acceptance tolerance widened. Previous progress entries remain intact.

Phase 1C was subsequently approved: strict CSV/Parquet export/import, versioned
manifests, split isolation, quality reports, real-observation template/adapter and
pilot reproducibility evidence. Preserve all previous tests and progress history.
The full research configuration is planned only: 35 configurations, 700 independent
runs, expected 97,105 observations, 60/10/10/20 percent train/validation/ID/OOD runs.
Review pilot quality and resource estimates before separately authorizing that generation.
No EDA notebooks, preprocessing fitting or model training belong to this phase.

Phase 1C acceptance requires fixed seeds, source/environment digests, strict ingestion,
all status/target distinctions, original-versus-round-trip equality, temporary repeat
equality, actual performance measurements, preserved tests and updated hash lock.
See DATASET_PIPELINE, DATASET_CARD and PILOT_DATASET_REPORT for implementation/evidence.

## Phase 1C full research release and Phase 2 boundary

The separately authorized research_v1 schedule was generated and frozen without
changing scenario assumptions, seeds or closing policies. Actual: 97,238 observations,
700 runs and 35 configurations. Internal and independent CLI integrity validation
passed. RESEARCH_DATASET_REPORT contains outcome availability, performance and limits;
RESEARCH_DATASET_EVIDENCE contains exact hashes and environment/source identity.

Phase 2 may begin only after separate scope authorization. Keep ID/OOD test partitions
sealed for final evaluation: structural checks are allowed, but test targets must not
influence feature selection, transformations, model choice, calibration or thresholds.
Use training for fitting and validation for tuning. No Phase 2 work has begun.


## Phase 2 approval and boundary

Phase 2 scientific EDA is approved after clean research release ff4c665. The frozen
protocol precedes development outcome analysis. Primary scope is train only; validation
requires an explicit purpose; ID/OOD tests remain protected. Requirements include
2,000 whole-run bootstrap replications, conditional survival analysis, 15-minute
restricted waits with 5/30-minute sensitivities, seven hypothesis assessments, four
fresh-kernel notebooks, figures, feature audit and measured reproducibility evidence.
Phase 3A results and limitations are recorded in PHASE3A_REPORT.md and
PHASE3A_EVIDENCE.json. Phase 3B model implementation requires separate approval;
ID/OOD outcome partitions remain protected until Phase 3D.

## Phase 3B approved implementation and completion

The separately approved standalone-ML phase implements the frozen 15-configuration,
five-fold search over 420 training runs, fold-local preprocessing and baseline fitting,
validation selection, secondary restricted/exact-known tasks, logistic probabilities,
paired whole-run intervals, diagnostics and trusted-local model persistence.

All 118 planned estimator fits and six baseline fits completed in the verified run.
XGBoost is the development candidate under the predeclared 0.05-minute tie rule.
See ML_PROTOCOL, PHASE3B_REPORT, PHASE3B_EVIDENCE and MODEL_CARD for measured outcomes,
the preserved failed first attempt, artifact replay, resources and limitations.
PROGRESS records final verification. The frozen research_v1 dataset remains unchanged;
no protected test outcomes entered ML objects. Independent probability horizons have
ordering violations and are not a survival model. No hybrid model has been implemented.

Phase 3C requires separate authorization. Preserve the frozen primary target and
comparison rules; continue protecting ID/OOD outcomes until Phase 3D. No dataset
regeneration or validation-driven search expansion is authorized by this completion.

## Phase 3C completion and Phase 3D boundary

Phase 3C Stages 1–4 are implemented and verified. The frozen candidates for Phase 3D
are the standalone XGBoost point model and both residual hybrids. A separate Y15
interval model and coherent service-probability model have their own artifacts.
PHASE3C_REPORT and PHASE3C_EVIDENCE consolidate saved measured validation results,
artifact identities, provenance correction and limitations. The full regression
suite passed without changing dependency pins or regenerating research_v1.

Phase 3D requires separate authorization and a frozen evaluation plan before opening
ID/OOD outcomes. No test-driven model selection, threshold tuning or feature changes
are allowed. Report ID and held-configuration OOD results separately, with common
supported cohorts, run-level uncertainty and existing synthetic/real-world limits.

## Phase 3D completion

The separately authorized frozen protocol at commit `51cae93` was executed once
per protected partition. Both primary practical-improvement checks passed for the
preselected standalone XGBoost versus queue-state, conditional on the observed ID
and held-out OOD configurations. Standalone XGBoost remains the candidate. Forest's
lower test MAE and interval undercoverage are reported without tuning or selection.
See PHASE3D_REPORT, PHASE3D_EVIDENCE, the saved execution receipts and MODEL_CARD.
No Phase 4 scope or deployment is authorized by this evaluation.

## Phase 4 backend completion

Phases 4A–4D implement the local FastAPI foundation, trusted frozen inference,
SQLite operational snapshots and bounded operator-only historical analytics.
The backend is suitable for local synthetic demonstration and contract testing.
The next phase needs separate authorization. Before any campus pilot or external
deployment, define collection permission, retention, TLS and operator identity,
rate limiting across workers, database backup and PostgreSQL migration, real-world
validation, monitoring and a future-state forecast protocol. Snapshot analytics
must not be described as measured waiting-time or throughput analytics.

## Phase 5 frontend completion

Phases 5A-5D implement the React/TypeScript foundation, API-backed customer
experience, token-gated operator analytics and aggregate ingestion, and a
research transparency page grounded in frozen evidence. The five routes,
Chromium workflows, dependency audit and measured bundle sizes are documented
in FRONTEND_REPORT and FRONTEND_EVIDENCE. No deployment or production identity
system is included. Future work requires separate approval for deployment,
real-world validation, operator identity, and future-state forecasting.

## Phase 6A local containerization

The approved local-only implementation adds digest-pinned non-root Python and
React/Nginx images, same-origin routing, an explicit SQLite volume, Linux
x86-64/Python 3.12 hash locking and trusted eight-file model staging. Local
Compose build, readiness, synthetic provenance, inference replay, operator
fail-closed responses, restart persistence and sampled resources were verified.
The full measurements and failed-attempt history are in PHASE6A_REPORT and
PHASE6A_EVIDENCE. The approved consistency guard now withholds incompatible
service probabilities, retains unchanged frozen point models, and reports
separate interval-point consistency. Validation-only findings are in
CROSS_MODEL_CONSISTENCY and CROSS_MODEL_GUARD_EVIDENCE. External deployment
remains separate work requiring authorization.

## Phase 6B and 6C local release engineering

Phase 6B added artifact-free GitHub Actions jobs, a separate manual trusted
verification workflow and an explicit eight-test frozen-model boundary. The
committed `b2366dc` checkout passed 358 artifact-free backend tests without
ignored model binaries or research data. GitHub-hosted execution remains
unverified; a protected trusted runner and offline store are not provisioned.

Phase 6C adds a local synthetic-only Compose override, a separate local
operator profile, fixed optional fictional aggregate history and a verified
eight-file serving archive. Container browser testing found and fixed Nginx
JavaScript MIME handling. The original fixed demo remains unchanged. Full
local regression and measured container behavior are in PHASE6C_REPORT and
PHASE6C_EVIDENCE. Public cloud deployment, trusted artifact distribution,
per-user identity, TLS, backup/retention and real-world validation remain
outside this phase.

## Phase 6D portfolio release preparation

The portfolio README, architecture diagrams, screenshot selection, license
review and release checklist are prepared. The local release candidate has
been checked in an isolated artifact-free snapshot and with trusted local
model provisioning. Phase 6D verification and limits are recorded in
[PHASE6D_REPORT.md](PHASE6D_REPORT.md). The GitHub repository release remains
pending hosted CI verification, separate model/dataset distribution rights,
trusted artifact distribution, historical author-identity disclosure review,
final commit review and explicit publication approval. The owner approved six
screenshots for repository display and MIT for source code; neither has been
committed.
