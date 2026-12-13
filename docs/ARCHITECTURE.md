# QueueLess architecture

## Status and decision context

This document describes the intended architecture. Only the Python package shell,
development tooling, and smoke test exist in Phase 0. The project uses Windows and
the existing Python 3.12 environment. No service is running.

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

Only `src/queueless/__init__.py` and `tests/test_smoke.py` are created now.

## Dependency direction and data flow

```text
Future frontend -> API -> services -> models and features -> domain
                          |
                          +-> storage adapters

Simulation / anonymous observations -> data validation -> features
    -> offline training -> evaluation -> versioned artifacts
    -> inference services
```

The diagram shows logical calls and data flow, not implemented infrastructure.
Core research modules must not depend on services, storage implementations, API,
or frontend. Orchestration supplies data to the core; storage adapters handle I/O.
Notebooks call the package rather than duplicating production transformations.

## Future data and prediction contracts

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

See [PROJECT_PLAN](PROJECT_PLAN.md) for the research and pilot protocols and
[PROGRESS](PROGRESS.md) for actual implemented capabilities and validation.
