# QueueLess

**Know before you go.**

QueueLess is a predictive queue intelligence portfolio project investigating
waiting-time forecasts, crowd levels, recommended visiting times, and operational
analytics for businesses.

**Status:** Phase 1A data contracts and simulation design implemented. Typed domain
models, object/collection validation, current-arrival feature extraction, and stable
configuration fingerprints are available. No simulator, datasets, trained models,
API, frontend, predictions, or experimental results exist yet.

## Research question

Can a hybrid model combining queueing theory and machine learning outperform
analytical queue models and standalone ML on the same evaluation scenarios?
This is a hypothesis, not a demonstrated result. Future simulated performance and
real-world predictive performance will be reported separately.

## Local development (Windows PowerShell)

Use the existing Python 3.12 `.venv` from the repository root. No environment
activation, Node.js, Docker, paid API, or GitHub Codespaces is needed for Phase 1A.

```powershell
& .\.venv\Scripts\python.exe -m pip install -e ".[dev]"
& .\.venv\Scripts\python.exe -m pip check
& .\.venv\Scripts\python.exe -m pytest
& .\.venv\Scripts\python.exe -m ruff check .
& .\.venv\Scripts\python.exe -m ruff format --check .
git check-ignore -v .venv/Scripts/python.exe
git status --short
git diff --check
```

The smoke test validates editable installation; unit tests cover domain contracts,
cross-record validation, censoring/abandonment semantics, feature exclusions, and
fingerprint stability. These checks do not validate prediction quality or an engine.
The tested dependency inventory is recorded in [PROGRESS](docs/PROGRESS.md).
Dependency ranges in `pyproject.toml` are not a lockfile; later installations may
resolve different versions. Establish a reproducible lock before experiments.

## Architecture and planned stack

A modular Python package will contain simulation, data validation, feature
engineering, analytical/ML/hybrid models, and evaluation. FastAPI and a future
React/Tailwind frontend will consume these capabilities without defining them.
SQLite is planned initially, with a deliberate PostgreSQL migration later.

Future phase-specific tools include Pandas, NumPy, SciPy, SimPy, scikit-learn,
XGBoost, FastAPI, MLflow, Docker, and GitHub Actions. Phase 0 installs only the
packaging and test/lint tooling and its required dependencies. Phase 1A adds no
dependencies and uses standard-library frozen dataclasses with explicit validation.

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
- [Future simulation design](docs/SIMULATION_DESIGN.md)
- [Development instructions](AGENTS.md)
