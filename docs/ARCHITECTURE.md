# QueueLess architecture

The [portfolio architecture diagrams](ARCHITECTURE_DIAGRAMS.md) show the
implemented application, research pipeline, inference guard and local
container profile. They describe the local synthetic demonstration, not a
public production deployment.

## Phase 4A transport boundary

`queueless.api.app.create_app()` builds an isolated FastAPI instance with lifespan,
`/api/v1` routing, restrictive CORS, request IDs, structured metadata-only logs,
and consistent validation/HTTP errors. `api.contracts` contains strict Pydantic
transport schemas; `api.settings` reads and validates environment configuration.
The prediction contracts map directly to the four arrival inputs (queue, active,
busy and UTC timestamp used for minute of day). Missing counters stay missing.
There is no artifact or database initialization in 4A. Health signals process
liveness; readiness returns 503 while either integration is unavailable.
Prediction routes validate input and return 503 without producing a prediction.
Services and repositories will be introduced only when their integrations exist.
All research models and feature engineering remain independent of FastAPI.

## Phase 4B verified inference

`ml.serving` verifies the source-controlled Phase 3D protocol identity, frozen
SHA-256 artifact digests, feature identity, metadata and model structure before
joblib deserialization. It owns the three immutable model objects per process:
standalone XGBoost for restricted Y15, the separate interval-associated point
model with its bounds, and the coherent survival model for cumulative service
probabilities. It has no HTTP or database dependency.

`services.prediction` turns validated current-arrival states into the four frozen
raw features in one DataFrame per request batch. It preserves unknown counts,
uses UTC minute of day, rejects zero operational counters, and returns typed
results in input order. `api.app` maps those results to versioned Pydantic
responses. The API has no artifact path input. Missing/corrupt/incompatible
artifacts produce a controlled 503; process health stays separate from model
and database readiness. The database remains unavailable in Phase 4B.

## Phase 4C operational storage

`domain.operational` defines operational locations and aggregate queue snapshots
separately from per-customer `QueueObservation`. Snapshot IDs and provenance
references are anonymous UUID4 values. Snapshots retain UTC measurement and
ingestion timestamps, source type, measurement method, nullable counts and
derived measurement status. No customer-level event or personal identifier is
stored in the operational SQLite schema.

`storage.repositories.OperationalRepository` is the storage interface.
`storage.sqlite.SQLiteOperationalRepository` uses short per-operation connections,
parameterized SQL, enabled foreign keys, explicit versioned SQL migration 001,
transaction rollback, constraints and a measurement-time index. The database
is initialized by an explicit CLI command; normal app startup checks readiness
without creating or seeding a file. A future PostgreSQL adapter can implement
the same interface with a separate migration path.

`services.queue_status` computes measurement age and freshness from the most
recent measurement timestamp, not insertion order. Missing, stale, synthetic
and clock-skew states remain distinct from fresh operational measurements.
The HTTP write route accepts authenticated real aggregate measurements only;
it is disabled when no operator token is configured. The fixed fictional demo
seed writes synthetic snapshots only to a `synthetic_demo` location. Database
and model readiness are checked independently; predictions remain available
when the database is unavailable.


## Status and decision context

QueueLess now has Phase 1 simulation/data contracts, frozen Phase 2/3 research
evidence, and a Phase 4D API with verified inference, operational SQLite and
snapshot analytics. The project uses Windows and Python 3.12. The frontend and future
forecasting system are not implemented.

## Decisions

1. **Modular monolith:** one Python package and repository keeps an individual
   project manageable. Modules provide boundaries without deployment complexity.
2. **src layout:** editable installation makes package discovery explicit and
   avoids accidentally testing imports from the repository root.
3. **Framework-independent research core:** simulation, statistical/analytical
   models, ML, feature engineering, and evaluation never import API/frontend code.
   They operate on explicit inputs and outputs, not request objects or ORM sessions.
4. **Offline training, online inference:** training produces versioned artifacts;
   inference loads a validated artifact and shares feature transformations.
5. **SQLite first:** storage adapters isolate persistence. PostgreSQL still needs
   deliberate schema migration, concurrency checks, and operational testing.
6. **Incremental dependencies:** Phase 0 has no runtime dependencies. Setuptools
   provides packaging; pytest and Ruff provide test/lint/format checks. Python
   compatibility is initially restricted to the tested 3.12 minor series.
7. **Scientific integrity:** provenance, explicit units, seed management, temporal
   evaluation, and separate synthetic/real reporting are part of the design.
8. **Privacy by data minimization:** no names, phone numbers, facial identities, or
   other personal identifiers are needed for queue observations.

## Planned module responsibilities

| Location | Responsibility |
| --- | --- |
| src/queueless/domain | Shared definitions, units, validation, prediction contracts |
| src/queueless/simulation | SimPy processes and managed stochastic scenarios |
| src/queueless/data | Ingestion, provenance, validation, dataset preparation |
| src/queueless/features | Shared training/inference feature transformations |
| src/queueless/models | Analytical/statistical, ML, and hybrid estimators |
| src/queueless/evaluation | Splits, metrics, uncertainty/calibration evaluation |
| src/queueless/services | Forecast, visiting-time recommendation, analytics orchestration |
| src/queueless/storage | Persistence adapters and future migrations |
| src/queueless/api | FastAPI transport, request/response validation |
| frontend | Future React/Tailwind presentation |
| configs | Versioned scenario and experiment configuration |
| data/synthetic and data/real | Explicitly separated, ignored generated/local data |
| notebooks | Exploration using reusable package functions |
| artifacts | Ignored generated model/experiment outputs |
| tests/unit and tests/integration | Future behavior and boundary tests |
| .github/workflows | Future continuous integration |

Implemented: `domain` contains validated configuration, observations, enums, arrival
features, seed/run/provenance metadata, and SHA-256 configuration fingerprints.
`data.validation` performs in-memory cross-record checks. `tests/unit` covers these
contracts, while the existing smoke test covers editable installation. Other listed
modules remain planned except for the Phase 1B simulation package described below.
Phase 1C now includes a strict CSV ingestion adapter with collection-session metadata.

## Phase 1B QueueSim

`simulation.engine.simulate` orchestrates a fresh SimPy Environment for each run.
Arrival, completion, and availability producers use public processes/timeouts. The
driver drains all notifications at one timestamp using public peek/step interfaces
before reducing completions, availability requests, FIFO dispatch, and arrivals.
There is no replacement event heap or mutation of private SimPy Resource capacity.

| Module | Responsibility |
| --- | --- |
| arrivals | Piecewise Poisson sampling, including zero-rate segments |
| service | Deterministic/exponential/lognormal sampling in seconds |
| queue | Shared FIFO admission sequence |
| counters | Busy/operational states and pending non-preemptive withdrawal |
| recording | Raw customer state, event trace, schema-1.0.0 observations |
| metrics | Exact time integrals, cohort summaries, Little's-law correction |
| random_streams | SeedSequence child seeds and explicit PCG64 generators |
| scenarios | Seven configurable synthetic profile factories via make_scenario |
| results | Immutable result wrapper, existing metadata/observation contracts |
| validation | Bounded replicated benchmark and distribution diagnostics |
| __main__ | One-scenario CLI with explicit metric units |

The engine imports domain and data.validation; domain/data.validation do not import
SimPy or NumPy. Phase 1C data orchestration imports the simulation entry point.
Every result builds existing observations and passes collection validation. Summary
mode discards those objects after validation and avoids event trace retention, while
retaining raw per-customer state during execution for exact quantiles. Memory is
linear in arrivals per run, not in the number of sequential replications.

Per-event guards check conservation, nonnegative queue state, counter capacity,
assignment uniqueness, service-time ordering, availability, and monotonic time.
Execution metadata (including wall-clock timestamps) is separate from deterministic
event/observation/metric content. Origin and seed manifests are explicit. Injected
arrival/service callables are test seams, recorded as such in provenance; the ordinary
scenario fingerprint does not fingerprint arbitrary injected Python code.

The Windows/Python 3.12 hash lock covers runtime and development tools. Portable
dependency ranges remain in pyproject.toml; Linux reproducibility is unverified.

## Phase 1A decisions

- Use frozen keyword-only dataclasses, immutable tuples, enums, and explicit runtime
  checks. No new dependency or API framework is needed for research contracts.
- Keep object validation in the domain and collection/reference validation in data.
  Construction cannot check external references, so both levels are required.
- UTC event timestamps and explicit seconds/minutes prevent ambiguous durations.
  None means unknown; incomplete evidence is not automatically censoring.
- Abandonment is a separate competing outcome, never a completed service-wait target.
- Distinguish configured, operational, busy, idle, and unavailable counters. Phase 1A
  checks bounds but cannot replay dynamics without an engine/event log.
- Schema 1.0.0 rejects unsupported versions. Future migrations must be explicit,
  preserve originals, and pass compatibility tests.
- Fingerprints use versioned canonical JSON and SHA-256. Sequence order is preserved,
  including counter order for deterministic dispatch; integral floats normalize.
- The current-arrival extractor returns a small immutable allowlist, requires the
  prediction origin to equal arrival, and excludes post-outcome/provenance fields.
  Future 15/30/60-minute forecasting needs its own point-in-time availability contract.
- Contract metadata describes reproducibility; it does not prove seed derivation,
  actual collection latency, absence of PII in free text, or simulator execution.

## Dependency direction and data flow

```text
Future frontend -> API -> services -> models and features -> domain
                          |
                          +-> storage adapters

Simulation / anonymous observations -> data validation -> features
    -> offline training -> evaluation -> versioned artifacts
    -> inference services
```

The diagram shows planned logical calls and data flow, not deployed infrastructure.
Core research modules must not depend on services, storage implementations, API,
or frontend. Orchestration supplies data to the core; storage adapters handle I/O.
Notebooks call the package rather than duplicating production transformations.

## Data contracts and future prediction responses

Define waiting time as arrival to service start, in minutes. Record service duration
separately. Use timezone-aware observation and prediction timestamps, explicit
horizons, capacity/staffing, and provenance. A future prediction response should
include point estimate, interval and nominal coverage when supported, model version,
source observation time, generation time, data age, and availability/staleness status.
Never present an unavailable or unsupported interval as calibrated confidence.

Queueing estimates must communicate invalid assumptions or unstable regimes instead
of silently returning misleading finite steady-state waits. Recommendations should
honor opening hours and staffing and fall back honestly when data is stale.

## Reproducibility, privacy, and validation

Use recorded master/child seeds and explicit random generators; retain configuration,
code revision, data provenance, environment inventory, and split definitions with
future experiments. Version ranges alone do not lock an environment. Track artifacts
through metadata rather than committing large binaries or observations.

Use anonymous aggregate counts and minimally precise durations/time buckets. Before
the future campus cafeteria pilot, obtain operator permission, assess timestamp
re-identification risks, and establish access and retention rules. Report simulated
performance and held-out real-world predictive performance separately. Prediction
intervals and confidence/probability calibration must be evaluated on suitable
held-out windows and monitored for drift.

See [DATA_DICTIONARY](DATA_DICTIONARY.md) for implemented contracts and limitations,
[SIMULATION_DESIGN](SIMULATION_DESIGN.md) for engine semantics,
[SIMULATION_VALIDATION](SIMULATION_VALIDATION.md) for actual benchmark evidence,
[PROJECT_PLAN](PROJECT_PLAN.md) for the research and pilot protocols, and
[PROGRESS](PROGRESS.md) for actual implemented capabilities and validation.

## Phase 1C dataset engineering

Dataset orchestration wraps existing domain contracts, never duplicates them. Strict
serializers, run-level split assignments, manifests and structural quality form a
separate data layer. PyArrow is optional for core simulation but required for dataset
commands. CSV/Parquet are both written and compared to the original observations.
Generation stages files and publishes only after domain/integrity checks. No database,
API, frontend or ML dependency is introduced.

Fixed global replication indices prevent stream reuse across configurations. Behavioral
identity supplements the existing full configuration fingerprint to catch relabeled
held-out duplicates. Observation-only retention preserves results and drops event
traces. See DATASET_PIPELINE for module boundaries, memory limitations, logical identity,
strict formats and future four-part research splits.


## Phase 2 scientific analysis

The analysis package depends on existing domain/data contracts and does not define
prediction services. access returns a scoped DevelopmentData object (training by
default); structural validation returns only identity/count/validity. Protected run
outcomes and manifest metrics are not returned. Descriptive/run aggregation, inference,
survival, queueing annotations, figures and reporting are separate modules. The source
file digest for analysis is distinct from the frozen dataset-generation digest.

Queueing annotations use simulator truth and are retrospective only. Stratified
whole-run bootstrapping preserves configuration strata; no customer-level iid claim.
Notebook calculations call package functions and use a local venv kernelspec written
only under ignored artifacts. Both fresh executions must have equal numerical output.

## Phase 3A mathematical baselines and evaluation

`evaluation.targets` constructs fixed-follow-up outcomes without turning censoring
bounds into exact waits. `evaluation.features` exposes a small current-arrival
allowlist; history values remain unavailable until measurement-time availability is
established. `evaluation.baselines` contains training-fitted empirical summaries,
an explicitly approximate workload estimator, and M/M/c Erlang-C calculations.
`evaluation.runner` uses the protected analysis loader, fits on training, and accepts
only training or explicitly scoped validation. The CLI writes compact summaries below
ignored `artifacts/evaluation/`.

Baseline settings live in `configs/evaluation/phase3a_v1.json`. Mathematical
steady-state outputs are unavailable for unstable utilization or zero capacity.
Current scenarios are synthetic and nonstationary; queueing formulas are reference
baselines, not empirical service claims. ID/OOD partitions remain inaccessible until
Phase 3D.

## Phase 3B standalone ML

The ml package separates Arrow partition access, metadata-only grouped folds, arrival
feature transformations, sklearn pipelines, bounded training orchestration, diagnostic
experiments, and trusted-local artifacts. evaluation.comparison accepts predictions
from any model and reports common cohorts plus both customer-weighted and equal-run
paired whole-run uncertainty. Domain observations and Phase 3A target constructors
remain shared contracts; no estimator consumes baseline predictions or simulator truth.

Partition selection precedes Python outcome conversion. Shared Parquet row groups may
still be physically read by Arrow, but protected rows never become Python observations
or training/evaluation frames. Every preprocessing pipeline is refitted inside its
training fold. Configuration labels are used only for grouped splitting and reporting.

Forest fit uses two threads and inference uses serial tree summation for exact replay.
Other CPU estimators and BLAS are limited to two threads. The CLI supervisor enforces
a two-hour experiment budget and records checkpoint summaries. Large generated models,
prediction arrays and experiment snapshots stay beneath ignored artifacts/ml/.

## Phase 3C research components

`ml.hybrid` composes a learned baseline with a residual XGBoost estimator. Inner
whole-run baseline fits generate leakage-safe residual targets before an outer fit.
`ml.intervals` wraps a separately trained point model with a split-calibrated
bounded Y15 interval. `ml.survival` trains interval-specific logistic hazards and
composes them into monotone cumulative service probabilities. Each component is
independent of API/frontend implementations and retains the shared arrival feature
transformer and target contracts. Results and artifacts stay under ignored
`artifacts/ml/`; tracked PHASE3C_EVIDENCE contains measured summaries and hashes.

## Phase 4D operational backend

`api.app` owns transport middleware, request IDs, bounded bodies, per-process
request limits, operator authentication and controlled errors. `api.operational`
exposes location, queue-status, ingestion and operator-only analytics routes.
Pydantic transport contracts are separate from `domain.operational` and the
`storage.repositories.OperationalRepository` interface. `storage.sqlite` uses
versioned SQL migrations, bounded measured-time queries, foreign keys and short
transactions; a PostgreSQL adapter can implement the same interface later.
`services.analytics` computes observation-weighted statistics from measured
aggregate snapshots. Empty buckets and missing counters remain undefined. The
service never estimates actual waits, arrival rates or throughput from snapshot
data. Source filtering follows the immutable location kind. `services.prediction`
continues to use trusted frozen research artifacts independently of SQLite.
There is no automatic demo seed, live telemetry or forecasting engine.

## Phase 5A frontend foundation

`frontend/` is a separate React 19/strict TypeScript SPA built with Vite 8 and
Tailwind 4. React Router owns the five client routes. TanStack Query is present
for later freshness-aware server state; Phase 5A shells make no data queries.
`src/components/ui.tsx` provides the shared accessible primitives and
`src/styles.css` defines brand tokens, focus treatment, a responsive layout
and reduced-motion behavior using system fonts. `src/api/contracts.ts` mirrors
the versioned FastAPI transport schemas with runtime Zod validation.
`src/api/client.ts` centralizes typed errors, cancellation, timeouts and bounded
GET-only retries. Its default `/api/v1` base uses a Vite development proxy.
`QUEUELESS_DEV_API_TARGET` configures the server-side proxy for backend ports
8000 or 8001; operator secrets are never injected into the client bundle.
At the Phase 5A milestone, route shells did not claim to provide measured queue
status, model predictions or operational analytics.

## Phase 5B customer experience

`frontend/src/features/customer/` owns the landing, dashboard, location and
prediction views. `queries.ts` uses TanStack Query with five-minute location and
30-second status cache freshness; status requests use a four-worker bound and
support cancellation. The shared typed client and Zod runtime contracts remain
the only API boundary. No automatic polling or synthetic fallback is used.

The dashboard renders only locations returned by the API, preserves null counts,
and keeps the snapshot source and freshness visible. Location details retain UTC
measurement and ingestion times, source, provenance and missingness. A prediction
uses the snapshot's recorded measurement timestamp and requires a measured queue
count and positive operational capacity. Stale and synthetic observations are
explicitly scenario-labeled. The prediction component is keyed to the snapshot
identity and values, so a changed measurement discards the prior result and aborts
an obsolete request. POST requests are user-triggered and never auto-retried.

The standalone XGBoost restricted Y15 output is separate from the interval
artifact's point and bounds. Coherent cumulative service-start probabilities use
simple accessible CSS bars. No operational analytics, forecasting, visit-time
recommendations or operator access are implemented in the customer feature.

## Phase 5C operator dashboard

The `/operator` route is lazily loaded. The analytics chart module is a second
lazy chunk, so Recharts is absent from the initial customer bundle. The shared
typed API client sends the server-configured operator token only in an
`Authorization: Bearer` header. It is held in the operator component's memory;
neither browser storage nor frontend environment variables contain it. The
operator route cancels private requests and removes private TanStack Query
entries on exit or unmount. Authentication errors return to the masked access
screen. This is a shared-token boundary, not per-user production identity.

`frontend/src/features/operator/` owns bounded UTC range validation, analytics
charts, exact bucket tables and real-only ingestion. Analytics use the existing
backend `GET /locations/{id}/analytics` contract: 31-day maximum, 1,000 bucket
maximum, 15/30/60-minute widths, and source-isolated aggregate observations.
Queue charts show observed bucket summaries with null gaps and no smoothing.
Counter utilization is shown as one overall observation-weighted statistic,
because the API does not expose per-bucket utilization. Completeness charts
show measured and missing field counts, with text alternatives. No wait,
throughput, arrival-rate or time-weighted values are inferred from snapshots.

Ingestion uses the existing `POST /observations` contract with a client-generated
anonymous UUID4, required provenance UUID, UTC measurement time and nullable
counts. Only active operational locations are offered; the backend still checks
authorization, source and integrity. Submission requires explicit confirmation,
does not retry automatically, and cannot create synthetic demo records.

## Phase 5D research presentation and browser verification

`frontend/src/features/research/` contains a curated display of frozen Phase
3A-3D and dataset evidence. Focused tests compare values with tracked evidence
files. The research page and Recharts views are separate lazy routes. Validation
and protected ID/OOD outcomes remain visibly separate; charts have exact text
alternatives, explicit units, and no animation. The browser does not access raw
research datasets or perform model fitting.

Playwright Chromium tests start a disposable SQLite backend seeded only with
the fictional demo and use a generated test-only operator token. Real ingestion
is tested against an intercepted browser fixture and never writes to the demo
database. Screenshots and test outputs stay under ignored `artifacts/`.

## Phase 6A local container boundary

The multi-stage backend image installs a Linux x86-64/Python 3.12 hash-locked
serving environment and copies source to `/opt/queueless/src/queueless`, the
layout expected by the existing trusted loader. The eight-file model bundle is
staged from verified local frozen artifacts and mounted read-only, never copied
into the image. An explicit SQLite volume holds only operational/demo data.
The container is non-root with a read-only root filesystem; backend readiness
requires both verified models and initialized storage.

The multi-stage frontend image uses the exact npm lock, serves static files as
non-root Nginx, and proxies `/api/v1/` to the internal backend. Compose publishes
only the frontend on loopback. No operator token is configured in this local
profile, so protected writes and analytics fail closed. Schema creation and
fictional seeding are separate, explicit commands. Source code and research
datasets remain outside the runtime model bundle. See DEPLOYMENT.md for paths.

Cross-model monotonic horizon probabilities do not constrain separately fitted
Y15 point models. A pure service-layer feasibility check assesses both points
against necessary bounds; the API withholds probabilities when the standalone
point conflicts and reports each point's status. Frozen inference artifacts
and Phase 3D scientific evidence remain separate from this serving policy.

## Phase 6B verification boundary

The public CI workflow installs exact Windows/Python 3.12 hashed wheels for
artifact-free backend checks, npm dependencies from the lock for frontend
checks, and builds the digest-pinned Linux runtime images. Its pytest marker
excludes only eight tests that require ignored frozen model files. The separate
manual, main-only trusted workflow verifies the eight-file manifest and frozen
research dataset identity from an access-controlled offline store before any
joblib deserialization, then runs all backend and Chromium tests. No research
dataset is copied into the checkout. The Playwright server uses a disposable
OS-temp SQLite file and an in-memory test token on either Windows or Linux.
`.gitattributes` keeps text LF and preserves the raw Phase 3D protocol bytes
across Windows checkouts. See CI_CD.md for workflow triggers and limits.

## Phase 6C local demonstration boundary

`compose.demo.yaml` places the backend only on an internal Docker network and
publishes Nginx only on loopback. It forces operator access off; no ingestion or
analytics token is present. `compose.operator.yaml` is a separate local project
and volume for test-only authorized analytics. Both reuse the non-root,
read-only runtime images and read-only, SHA-verified model mount. SQLite schema
and fictional snapshots are opt-in commands, never startup side effects.

The original `demo_canteen` two-snapshot state remains the application
regression fixture. The separate `demo_history_canteen` contains 20 fixed
fictional aggregate snapshots with explicit missingness. Neither location is a
real operational feed or the research_v1 dataset. `tools/release_bundle.py`
creates a local deterministic ZIP of exactly eight tracked-manifest-pinned
serving files; it validates every byte before provisioning and never
deserializes the archive. Nginx serves Vite JavaScript with the correct MIME
type, confirmed by Chromium against the containerized UI.
