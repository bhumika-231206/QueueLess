# QueueLess

**Know before you go.**

QueueLess is a predictive queue intelligence portfolio project investigating
waiting-time forecasts, crowd levels, recommended visiting times, and operational
analytics for businesses.

**Status:** Phase 6C local synthetic demonstration is implemented. The frontend includes customer, operator, and research transparency routes. The API serves verified
frozen models, SQLite aggregate snapshots and operator-only historical analytics.
Operator ingestion and analytics are disabled unless a token is configured.
Phase 3B/3C research artifacts remain frozen.
Phase 2 added training-only scientific EDA and reproducible notebooks.
Phase 1C provides strict CSV/Parquet datasets, versioned manifests,
run-isolated splits, structural quality reports and privacy-preserving ingestion.
QueueSim and all Phase 1A contracts remain available. The approved synthetic pilot and full research_v1 dataset are generated and validated.
Saved local research models are synthetic only. The customer frontend displays API
locations and timestamped queue snapshots, and requests current-arrival research
predictions only after an explicit action. There is no live feed, future queue
forecast, or real-world predictive evidence.

For loopback-only Docker startup, trusted model archive provisioning, explicit
fictional seeding and the separate authorized local operator profile, see
[DEMO_GUIDE.md](docs/DEMO_GUIDE.md). This is a local portfolio demonstration,
not a public deployment. Actual checks and limitations are in
[PHASE6C_REPORT.md](docs/PHASE6C_REPORT.md).

## Customer frontend (Phase 5B)

Run the backend and frontend separately. The frontend uses the relative `/api/v1`
base and a configurable Vite development proxy. Exact Windows `npm.cmd` commands,
including port 8001 configuration, are in [frontend/README.md](frontend/README.md).
The dashboard never inserts demo locations; the optional fictional canteen appears
only after the explicit `seed-demo` command below. Its fixed January 2026 snapshot
is labeled synthetic and historical. The location page can request a model estimate
for that recorded state, using its original timestamp. Restricted Y15, the separate
interval point and bounds, and service-start probabilities are presented distinctly.
Synthetic evaluation cannot establish live or real-world accuracy.

## Operator workspace (Phase 5C)

The `/operator` route requires the existing backend shared token. It is entered
into a masked field, held only in page memory, and sent in authorization headers.
Exit or navigation away clears it and cancels private requests. A server-side
token must be configured for analytics and ingestion; without it, access fails
closed. See [frontend setup](frontend/README.md) and [backend operator security](docs/API.md).
Shared-token access has no per-user identity or durable audit and is not
production authentication.

Authorized operators can inspect bounded, observation-weighted aggregate
analytics with explicit synthetic/real provenance and missing buckets. The
real-only ingestion form requires a confirmed anonymous aggregate measurement;
it cannot submit to fictional demo locations. No personal identifiers,
forecasting or inferred waiting-time statistics are collected or shown.

## Research transparency (Phase 5D)

The `/research` route presents frozen synthetic Phase 3A-3D findings, including
validation and protected ID/OOD results in separate charts, hybrid negative
findings, interval undercoverage, probability ordering, and source references.
It does not load research datasets in the browser. See
[frontend setup](frontend/README.md) and the measured
[frontend verification report](docs/FRONTEND_REPORT.md). Chromium browser tests
use a disposable, explicitly seeded synthetic database and test-only secret.

## Local container profile (Phase 6A)

Digest-pinned Linux images provide a same-origin React frontend and internal
FastAPI backend for **local synthetic demonstration**. Trusted frozen serving
artifacts are staged and SHA-256 verified outside Git; SQLite persists in a
named volume. The backend has no published host port, and operator analytics
and ingestion remain disabled without a server token. Exact commands and
fresh-checkout artifact prerequisites are in [DEPLOYMENT.md](docs/DEPLOYMENT.md).

The [Prompt #033B audit](docs/CROSS_MODEL_CONSISTENCY.md) found a genuine
disagreement between independently trained restricted-wait points and
service-start probabilities, including the fictional demo state. Container
verification does not resolve it. An approved serving guard now withholds
incompatible service probabilities and keeps the frozen point models distinct.
See [the measured consistency audit](docs/CROSS_MODEL_CONSISTENCY.md) and
[Phase 6A report](docs/PHASE6A_REPORT.md); no public deployment was made.

## Clean-checkout CI (Phase 6B)

The [CI protocol](docs/CI_CD.md) separates public, artifact-free verification
from manual trusted verification. Public GitHub Actions jobs are configured for
Windows/Python 3.12 Ruff, dependency checks and **358 artifact-free backend
tests**; frontend typecheck, lint, format, **41 unit tests** and build; and
artifact-free Linux Docker builds. Eight backend tests and six Chromium
workflows require the ignored, frozen model bundle. The trusted workflow
verifies eight model files and the research dataset identity before staging
models from a protected offline store; it never uploads binaries. Local
temporary-checkout verification passed **366 full backend tests** and all six
Chromium workflows. GitHub-hosted workflows have **not** run, and the required
trusted runner/store are not provisioned. See the [Phase 6B report](docs/PHASE6B_REPORT.md).

## Research question

Can a hybrid model combining queueing theory and machine learning outperform
analytical queue models and standalone ML on the same evaluation scenarios?
This is a hypothesis, not a demonstrated result. Future simulated performance and
real-world predictive performance will be reported separately.

## Local development (Windows PowerShell)

### Phase 4 API and database

The API has health, readiness, verified frozen-model inference, locations and
aggregate queue status. Readiness is 200 only when both models and the explicitly
initialized SQLite database are available. Missing or incompatible integrations
cause controlled 503 errors. No live feed or real-world prediction accuracy is
claimed. See [API contracts and verified synthetic examples](docs/API.md).

Install from the Windows/Python 3.12 hash lock and refresh the editable package:

```powershell
& .\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements/windows-py312.lock
& .\.venv\Scripts\python.exe -m pip install -e . --no-deps --no-build-isolation
& .\.venv\Scripts\python.exe -m queueless.storage init
& .\.venv\Scripts\python.exe -m uvicorn queueless.api.app:app --host 127.0.0.1 --port 8000 --no-access-log
```

Swagger UI is at `http://127.0.0.1:8000/docs`; liveness is
`/api/v1/health` and readiness is `/api/v1/ready`. Environment variables:
`QUEUELESS_API_CORS_ORIGINS` is a comma-separated list of exact HTTP(S) origins
(empty by default), `QUEUELESS_API_MAX_BATCH_SIZE` is 1–1000 (default 100),
and `QUEUELESS_API_LOG_LEVEL` is DEBUG, INFO, WARNING, or ERROR. Configure
only trusted origins. Request logs contain a validated request ID, method,
route template, status and duration; they exclude bodies and credentials.
The Uvicorn access log is disabled in this command because it can contain raw
request paths and query strings.
`QUEUELESS_API_LOAD_MODELS=false` disables loading for isolated tests; the
default loads the three fixed artifacts once during application startup.
`QUEUELESS_API_DB_PATH` selects the SQLite file (default
`data/operational/queueless.sqlite3`, resolved from the current directory).
Initialization is explicit; startup does
not create or seed the database. `QUEUELESS_API_FRESHNESS_SECONDS` defaults to
300. Public observation writes remain disabled unless
`QUEUELESS_API_OPERATOR_TOKEN` is set to a private value of at least 32
characters. Keep that secret out of files and logs; use local loopback or TLS
when authenticating. Shared-token authentication still needs per-user identity,
audit and deployment review before use outside controlled local settings.

To add fixed, fictional synthetic demo snapshots after initialization, opt in:

```powershell
& .\.venv\Scripts\python.exe -m queueless.storage seed-demo
```

The demo location is labeled `synthetic_demo`; its fixed timestamps are old and
must never be interpreted as live queue measurements. Both commands accept
`--database PATH` before the command if a different local file is needed.


Use the existing Python 3.12 `.venv` from the repository root. No environment
activation, Node.js, Docker, paid API, or GitHub Codespaces is needed for Phase 1C.

```powershell
& .\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements/windows-py312.lock
& .\.venv\Scripts\python.exe -m pip install -e . --no-deps --no-build-isolation
& .\.venv\Scripts\python.exe -m pip check
& .\.venv\Scripts\python.exe -m pytest
& .\.venv\Scripts\python.exe -m ruff check .
& .\.venv\Scripts\python.exe -m ruff format --check .
git check-ignore -v .venv/Scripts/python.exe
git status --short
git diff --check
```

The smoke test validates editable installation; unit/integration tests cover contracts,
FIFO behavior, event ordering, outages, closing, state integrals, and replay. Statistical
tests use independent replications and fixed acceptance criteria. They validate the
specified simulation assumptions, not real-world predictive accuracy.
The tested dependency inventory is recorded in [PROGRESS](docs/PROGRESS.md).
Use the exact [Windows/Python 3.12 lock](requirements/windows-py312.lock) for the tested
environment. `pyproject.toml` retains portable dependency ranges; Linux compatibility
and cross-platform numerical reproducibility have not been verified. See
[dependency procedures](docs/DEPENDENCIES.md).

## Run QueueSim

```powershell
& .\.venv\Scripts\python.exe -m queueless.simulation --scenario normal_weekday --seed 20261214
```

This runs one synthetic four-hour scenario and prints the configuration fingerprint,
seed, arrival/completion counts, known-wait summaries, queue statistics, utilization,
and throughput with explicit units. Undefined metrics print `undefined`. It writes
no dataset files. Other scenario choices: `quiet_afternoon`, `lunch_rush`,
`understaffing`, `counter_breakdown`, `arrival_burst`, and `weekend`.

The library entry point is `queueless.simulation.simulate`. Use `summary_only=True`
to omit returned traces/observations while still constructing and validating
observations internally. Exact percentiles require per-customer state; this is not
a constant-memory streaming mode. Full mode retains events and observations. Use `retain_events=False` with
`summary_only=False` to retain validated observations without event traces.

For fast development checks, run `python -m pytest -m "not statistical"` through
the explicit `.venv\Scripts\python.exe` interpreter. Plain pytest includes the full
replicated suite (56.49 seconds in the recorded run). To refresh summary evidence:

```powershell
$env:QUEUELESS_VALIDATION_OUTPUT = 'docs/SIMULATION_RESULTS.json'
& .\.venv\Scripts\python.exe -m pytest -s
Remove-Item Env:QUEUELESS_VALIDATION_OUTPUT
```

Only replication summaries are saved, never customer-level research datasets.

## Run Phase 3A baselines

```powershell
& .\.venv\Scripts\python.exe -m queueless.evaluation
& .\.venv\Scripts\python.exe -m queueless.evaluation --validation
```

The CLI fits allowed baselines on training data, then reports training resubstitution
or the explicitly scoped validation partition. It does not load ID/OOD test outcomes.
Compact summaries go to ignored `artifacts/evaluation/`; target definitions,
assumptions, and measured synthetic results are documented in the Phase 3A docs.

## Architecture and planned stack

A modular Python package contains simulation, data validation, feature
engineering, analytical/ML/hybrid models, and evaluation. FastAPI and the
React/Tailwind frontend consume these capabilities without defining them.
SQLite is the operational store, with a deliberate PostgreSQL migration later.

Future phase-specific tools include Pandas, NumPy, SciPy, SimPy, scikit-learn,
XGBoost, FastAPI, MLflow, Docker, and GitHub Actions. Phase 0 installs only the
packaging and test/lint tooling and its required dependencies. Phase 1A added no
dependencies. Phase 1B adds NumPy and SimPy; contracts remain standard-library
dataclasses, independent of the engine and future API/frontend.

## Data contracts

Observation schema **1.0.0** distinguishes completed waits, confirmed right censoring,
abandonment, and unknown outcomes. Timestamps use aware UTC; derived durations are in
minutes. Unknown real measurements stay `None`. A current-arrival feature allowlist
rejects earlier forecast origins; 15/30/60-minute models are not implemented.
Configuration fingerprints use canonical JSON and SHA-256. Validate whole collections
with `queueless.data.validate_dataset` as well as constructing individual contracts.

## Responsible evaluation

Future observations will not require names, phone numbers, facial identities,
or other personally identifiable information. Synthetic data must retain explicit
provenance. Randomness, temporal splits, uncertainty calibration, and data freshness
will be documented for reproducible evaluation. A future campus cafeteria pilot
will assess real-world performance separately from simulator benchmarks.

## Project documentation

- [Project plan and research protocol](docs/PROJECT_PLAN.md)
- [Architecture and decisions](docs/ARCHITECTURE.md)
- [Verified progress and dependency inventory](docs/PROGRESS.md)
- [Data dictionary and schema](docs/DATA_DICTIONARY.md)
- [Simulation design and implemented algorithms](docs/SIMULATION_DESIGN.md)
- [Scientific validation and measured results](docs/SIMULATION_VALIDATION.md)
- [Dependency lock and platform limitations](docs/DEPENDENCIES.md)
- [Development instructions](AGENTS.md)

## Dataset pipeline

The hash lock includes PyArrow; the portable optional extra is `datasets`. The pilot
command refuses existing destinations. Review the fixed configuration before creating
another version. Research generation accepts only the exact approved research_v1 configuration.

```powershell
& .\.venv\Scripts\python.exe -m queueless.data generate --config configs/datasets/pilot_v1.json --output data/synthetic/queueless-pilot-v1
& .\.venv\Scripts\python.exe -m queueless.data validate data/synthetic/queueless-pilot-v1
& .\.venv\Scripts\python.exe -m queueless.data inspect data/synthetic/queueless-pilot-v1
& .\.venv\Scripts\python.exe -m queueless.data quality data/synthetic/queueless-pilot-v1
```

The generated bundle contains CSV, Parquet, splits, quality reports and a checksummed
manifest. It is ignored by Git. `tools/verify_pilot.py` generates into that same new
path, validates a temporary repeat, removes the repeat and records structural evidence;
it must not be rerun against an existing dataset. The header-only real template is
`templates/real_observations.csv`; no real records have been collected.

- [Dataset architecture, formats and split design](docs/DATASET_PIPELINE.md)
- [Synthetic dataset card](docs/DATASET_CARD.md)
- [Actual pilot report](docs/PILOT_DATASET_REPORT.md)
- [Machine-readable pilot evidence](docs/PILOT_EVIDENCE.json)
- [Future observation collection procedure](docs/DATA_COLLECTION_GUIDE.md)

## Frozen full research dataset

The first full synthetic research dataset contains 97,238 observations from 700
independent runs. It is stored under ignored `data/synthetic/queueless-research-v1/`.
Use structural validation without modifying the frozen bundle:

```powershell
& .\.venv\Scripts\python.exe -m queueless.data inspect data/synthetic/queueless-research-v1
& .\.venv\Scripts\python.exe -m queueless.data validate data/synthetic/queueless-research-v1
& .\.venv\Scripts\python.exe -m queueless.data quality data/synthetic/queueless-research-v1
```

Exact reproduction commands and the recorded source/environment digests are in
[RESEARCH_DATASET_REPORT](docs/RESEARCH_DATASET_REPORT.md) and
[RESEARCH_DATASET_EVIDENCE](docs/RESEARCH_DATASET_EVIDENCE.json).
ID and OOD test outcomes are reserved for final evaluation. Structural checks are
permitted; model, feature and threshold selection must use training/validation only.


## Phase 2 scientific EDA

Phase 2 uses the frozen [protocol](docs/EDA_PROTOCOL.md) and defaults to training only.
The optional `analysis` extra declares intent; use the exact Windows/Python 3.12 lock
for the tested environment. No full JupyterLab installation is required.

```powershell
& .\.venv\Scripts\python.exe -m queueless.analysis verify
& .\.venv\Scripts\python.exe -m queueless.analysis report
& .\.venv\Scripts\python.exe tools/execute_analysis_notebooks.py
```

Reports and seven PNG/SVG figure pairs go under ignored `artifacts/analysis/train/`.
Notebooks are under `notebooks/`; executed copies stay ignored. Validation access
requires `--partition validation --purpose "frozen protocol check"` and produces a
separate scope. ID/OOD partitions are rejected by analysis commands.
See [feature availability](docs/FEATURE_AVAILABILITY.md),
[EDA report](docs/EDA_RESEARCH_REPORT.md) and [evidence](docs/EDA_EVIDENCE.json).

Phase 3A baseline assumptions and results are in
[prediction targets](docs/PREDICTION_TARGETS.md), [baseline design](docs/BASELINE_DESIGN.md),
[evaluation protocol](docs/EVALUATION_PROTOCOL.md), and
[measured report/evidence](docs/PHASE3A_REPORT.md).

## Phase 3B standalone machine learning

The frozen [ML protocol](docs/ML_PROTOCOL.md) compares four regressor families using
five whole-run folds, then validation. [Measured results](docs/PHASE3B_REPORT.md),
[evidence](docs/PHASE3B_EVIDENCE.json) and [model card](docs/MODEL_CARD.md) record the
selected XGBoost development candidate, uncertainty, diagnostics and limitations.
ID/OOD outcomes remain protected. These synthetic results do not establish real-world accuracy.

Use the hash-verified Windows/Python 3.12 lock described in
[dependencies](docs/DEPENDENCIES.md). The `ml` extra declares the required libraries.
The following commands replay existing trusted local artifacts without fitting:

```powershell
& .\.venv\Scripts\python.exe -m queueless.ml evaluate --output artifacts/ml/phase3b_v1_verified --trusted-local
& .\.venv\Scripts\python.exe -m queueless.ml benchmark --output artifacts/ml/phase3b_v1_verified --trusted-local
& .\.venv\Scripts\python.exe -m queueless.ml inspect-artifact --artifact artifacts/ml/phase3b_v1_verified/models/xgboost.joblib
```

For an explicitly intended repeat of the frozen experiment, use a new destination:

```powershell
& .\.venv\Scripts\python.exe -m queueless.ml run --output artifacts/ml/phase3b_repeat
```

`cv` runs the training-only cross-validation stage. Existing protocol destinations
are refused. Complete preprocessing, models, predictions, checkpoints and timing
receipts stay under ignored `artifacts/ml/`. Never load untrusted joblib files;
checksums verify integrity but do not make pickle safe. Independent probability
horizons are not a coherent survival curve. Phase 3C adds separate hybrid, interval
and coherent service-probability artifacts. See the [Phase 3C report](docs/PHASE3C_REPORT.md)
and [evidence](docs/PHASE3C_EVIDENCE.json). Standalone XGBoost remains the development
candidate; the two hybrids are retained for Phase 3D comparison. ID/OOD outcomes
remain protected until the frozen Phase 3D evaluation.

The [Phase 3D protocol](docs/PHASE3D_PROTOCOL.md) and versioned config freeze dataset
and candidate hashes, cohorts, comparisons and reporting rules. The dedicated
`queueless.evaluation.final_cli verify` command checks identities without decoding
protected outcomes. Test evaluation requires separate authorization and its explicit
`--authorized-test-execution` flag; ordinary development loaders still reject tests.

Phase 3D has now evaluated the frozen ID and OOD partitions. The
[final report](docs/PHASE3D_REPORT.md), [machine-readable evidence](docs/PHASE3D_EVIDENCE.json),
[candidate table](docs/tables/phase3d_point.csv) and [figures](docs/figures/phase3d_point_mae.png)
record actual synthetic test results. Standalone XGBoost remains the preselected
candidate; OOD and real-world performance should not be conflated.

## Phase 4 backend

The local FastAPI backend serves verified frozen current-arrival models, SQLite
aggregate queue snapshots and operator-only historical analytics. It does not
forecast future queue states or claim live-data accuracy. See [API documentation](docs/API.md),
[backend report](docs/BACKEND_REPORT.md) and [model card](docs/MODEL_CARD.md).

On Windows, use the existing Python 3.12 virtual environment. The checked
Windows wheel lock is `requirements/windows-py312.lock`; install with
`& .\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements/windows-py312.lock`
when setting up an equivalent Windows environment. Initialize SQLite and opt in
to fictional synthetic examples explicitly:

```powershell
& .\.venv\Scripts\python.exe -m queueless.storage init
& .\.venv\Scripts\python.exe -m queueless.storage seed-demo
& .\.venv\Scripts\python.exe -m uvicorn queueless.api.app:app --host 127.0.0.1 --port 8000 --no-access-log
```

The optional `.env.example` lists settings but is not loaded automatically.
Set a fresh `QUEUELESS_API_OPERATOR_TOKEN` of at least 32 characters in the
server environment for ingestion and historical analytics. Do not commit it.
Without it, those endpoints return 403. `GET /api/v1/health` is liveness;
`GET /api/v1/ready` requires both initialized database and verified models.
Use `QUEUELESS_API_OPENAPI_ENABLED=false` to hide local Swagger/OpenAPI endpoints.
The controlled synthetic workflow can be replayed after explicit demo seeding:

```powershell
& .\.venv\Scripts\python.exe tools/verify_backend.py --database data/operational/queueless.sqlite3
```

## Phase 5A frontend foundation

The React/TypeScript frontend lives in [frontend](frontend/). It has the
QueueLess design system, accessible navigation, page shells and a runtime-
validated API client. Dashboard, location, operator and research pages are
explicitly marked incomplete; they show no invented queue data. Node.js 26
LTS and npm are already installed on this Windows machine. Use `npm.cmd`
because PowerShell blocks the `npm.ps1` wrapper; do not change execution
policy. From `frontend/`:

```powershell
npm.cmd ci --offline=false --cache ..\.venv\npm-cache
npm.cmd run dev -- --host 127.0.0.1 --port 5173
npm.cmd run typecheck
npm.cmd run lint
npm.cmd test
npm.cmd run build
```

The default browser API base is `/api/v1`. Vite proxies `/api` to a local
backend on port 8000 by default. To use port 8001, put
`QUEUELESS_DEV_API_TARGET=http://127.0.0.1:8001` in ignored
`frontend/.env.local` and restart Vite. A safe [example](frontend/.env.example)
and full [frontend setup notes](frontend/README.md) document configuration.
No operator token belongs in frontend environment variables.
