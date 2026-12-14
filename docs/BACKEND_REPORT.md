# QueueLess Phase 4 backend verification

Phase 4A–4D now provides a local FastAPI backend for frozen current-arrival
research models and SQLite aggregate queue snapshots. The base committed
revision was `ef9da84`; 4A–4C workspace changes were preserved. No model was
trained, recalibrated or replaced, and no research dataset was regenerated.

## Implemented behavior

The API factory loads the three hash-verified frozen artifacts once per process.
Overall readiness needs both models and an explicitly initialized SQLite file.
Direct predictions can still run when the database is unavailable. Location
list/detail, measured-time queue status and anonymous real aggregate ingestion
use the SQLite repository. The new operator-only analytics route filters by
location and source, limits windows to 31 days and 1000 time buckets, limits
measurements to 10000, and reports observation-weighted queue/counter summaries,
peak measured buckets, utilization, provenance and missingness. Empty buckets
remain null. Time-weighted queue length, actual waits, throughput and arrivals
remain undefined from snapshots alone.

The shared operator token is environment-configured, compared in constant time
and required for ingestion and analytics. No token means 403; invalid credentials
mean 401. Body size defaults to 1 MiB and per-process rate to 600 requests per
minute per client IP. CORS allows no origins by default; OpenAPI can be turned
off. Request logs omit bodies, credentials, raw paths and query strings. SQLite
uses transactions, constraints and a 5-second busy timeout. See [API](API.md)
and `.env.example` for exact settings and token rotation.

## Actual controlled workflow

`python -m queueless.storage --database .venv/phase4d_demo.sqlite3 init`
created schema v1. Explicit `seed-demo` inserted two fictional synthetic
snapshots. `tools/verify_backend.py` started the app in-process with the
unchanged verified models. Readiness, location, queue status, prediction and
authorized analytics all returned HTTP 200. Location kind was
`synthetic_demo`, snapshot source was `synthetic`, and freshness was
`synthetic_demo`. The same input replayed identical prediction JSON.

For the fixed 12:00–13:00 UTC demo window, analytics counted two measurements
in one occupied 15-minute bucket; three buckets were empty. Observed queue
mean/median/max were 3/3/4 and observed mean busy-to-operational ratio was
0.8333333333333333. The standalone XGBoost Y15 model returned
6.548007488250732 minutes for the controlled synthetic state. Its separate
interval-associated model returned point 4.867127418518066 with bounds
3.2188829709299727–6.51537186610616 minutes. These are synthetic model
outputs, not measured waits or live forecasts.

## Verification

- Full pytest: **350 passed, 4 warnings in 128.70 seconds**. The warnings were
  one Starlette/HTTPX deprecation and three scikit-learn logistic parameter
  deprecations. Eight Phase 4D focused tests passed.
- Ruff lint and format passed; `pip check` reported no broken requirements;
  `git diff --check` passed.
- The Windows/Python 3.12 83-distribution hash lock passed a full local-wheel
  ignore-installed dry run. No dependencies changed in Phase 4D.
- The local wheel built successfully and contains analytics, API routes and
  `migrations/001_initial.sql`.
- The frozen protocol and all three serving artifact SHA-256 hashes matched.
  The research dataset manifest matched its recorded SHA-256. Ordinary
  development scopes rejected both ID/OOD test requests. No protected
  outcomes were opened.

The initial sandboxed pytest and wheel attempts failed on Windows temporary
directory permissions. Retrying those commands with approved filesystem
access succeeded without relaxing tests or changing research decisions.
Full measured values and identities are in [BACKEND_EVIDENCE.json](BACKEND_EVIDENCE.json).

## Remaining deployment risks

Shared-token authentication lacks per-user audit and individual revocation.
Process-local rate limiting cannot enforce a global limit across workers or
trusted proxies. A public deployment needs TLS, a trusted reverse proxy,
identity and audit controls, backup/restore drills, retention policy and
monitoring. The SQLite adapter is local-first; PostgreSQL migration remains
future work. No real-world predictive accuracy, live data source or future
visit-time forecasting has been established.
