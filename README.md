# QueueLess

**Know before you go.**

QueueLess is a predictive queue intelligence portfolio project investigating
waiting-time forecasts, crowd levels, recommended visiting times, and operational
analytics for businesses.

**Status:** Phase 0 foundation only. No simulator, datasets, trained models, API,
frontend, predictions, or experimental results exist yet.

## Research question

Can a hybrid model combining queueing theory and machine learning outperform
analytical queue models and standalone ML on the same evaluation scenarios?
This is a hypothesis, not a demonstrated result. Future simulated performance and
real-world predictive performance will be reported separately.

## Local development (Windows PowerShell)

Use the existing Python 3.12 `.venv` from the repository root. No environment
activation, Node.js, Docker, paid API, or GitHub Codespaces is needed for Phase 0.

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

The single smoke test validates editable package installation, distribution
metadata, and the source location. It does not validate prediction quality.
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
packaging and test/lint tooling and its required dependencies.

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
- [Development instructions](AGENTS.md)
