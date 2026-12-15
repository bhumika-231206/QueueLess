# QueueLess local container profiles (Phases 6A–6C)

This profile is for **local synthetic demonstration only**. It is not a public
release or a real-world queue service. The approved guard in
[CROSS_MODEL_CONSISTENCY.md](CROSS_MODEL_CONSISTENCY.md) withholds conflicting
service probabilities. It does not establish real-world predictive accuracy.

Phase 6C adds explicit `compose.demo.yaml` and `compose.operator.yaml`
overrides. The first uses a private backend network, loopback frontend and an
empty operator token. The second is for authorized local testing only, with a
separate Compose project and volume. Nginx now includes the MIME type table;
container browser testing exposed that JavaScript was previously served as
`text/plain`. Use [DEMO_GUIDE.md](DEMO_GUIDE.md) for the verified archive,
seeding, startup, restart and shutdown commands. The bare `compose.yaml`
commands below document the earlier Phase 6A baseline.

## Prerequisites and trusted models

Use a working Linux x86-64 Docker daemon with Compose. The backend image uses
Python 3.12 and the Linux-specific, 27-wheel hash lock in
`requirements/linux-py312.lock`. The Windows lock is not used in containers.
The frontend image uses `npm ci` with `frontend/package-lock.json`. Base images
are digest-pinned. The backend uses the CPU-only XGBoost 3.4.1 distribution;
its frozen artifact replay was verified against Windows before local startup.

The eight files listed in `configs/deployment/serving_artifacts_v1.json` are
ignored local artifacts. They are never downloaded or retrained at startup.
If the original trusted files are already present under `artifacts/ml/`, stage
them once from the repository root:

```powershell
& .\.venv\Scripts\python.exe tools\provision_deployment_artifacts.py stage
& .\.venv\Scripts\python.exe tools\provision_deployment_artifacts.py verify
```

`stage` refuses to overwrite an existing bundle. A fresh checkout requires a
trusted offline copy of this exact eight-file bundle placed under
`artifacts/deployment/phase6a_v1/` with the manifest's relative paths. Run
`verify` before Compose. No public download source is established yet; this
is a clean-checkout and CI prerequisite. Joblib is a Python pickle format:
verify against the tracked pinned hashes before deserialization, and do not
accept user-supplied artifact paths. The deployment bundle and full research
dataset remain outside Git and outside Docker build contexts.

Phase 6B adds a separate manual trusted CI profile: a protected offline store
at `C:\QueueLessTrusted` must contain the eight model files under
`artifacts/ml/` and the original frozen dataset under
`data/synthetic/queueless-research-v1/`. `tools/prepare_trusted_ci.py` checks
all pinned hashes and the dataset identity before copying **only** the model
files into a fresh checkout. The public CI workflow never receives either
input. No trusted runner or artifact distribution channel is currently
provisioned; see [CI_CD.md](CI_CD.md).

## Explicit local startup

From the repository root:

```powershell
docker compose config --quiet
docker compose build
docker compose run --rm --no-deps backend python -m queueless.storage --database /var/lib/queueless/queueless.sqlite3 init
docker compose run --rm --no-deps backend python -m queueless.storage --database /var/lib/queueless/queueless.sqlite3 seed-demo
docker compose up -d --no-build
curl.exe http://127.0.0.1:8080/api/v1/ready
```

The schema and fictional data commands are separate and opt-in. The storage
CLI's default path is not the container volume; **always pass `--database`**.
The named `operational_data` volume persists through `docker compose down` and
container restarts. Review its contents before repeating `seed-demo`. Do not
use `docker compose down -v` unless intentionally deleting that local data.

Open `http://127.0.0.1:8080/`. The frontend serves static files and proxies
`/api/v1/` on the same origin. Only the frontend binds the host, at loopback
port 8080. The backend is on the internal Compose network. No operator token
is configured, so ingestion and operator analytics fail closed with HTTP 403.
The fictional snapshot is timestamped January 2026 and is not a live reading.
OpenAPI is disabled in this profile. Stop the local stack with:

```powershell
docker compose down
```

Both images run non-root with read-only root filesystems and temporary writable
`/tmp`; SQLite alone uses a persistent writable volume. Backend health is
based on `/api/v1/ready` and requires both the initialized database and
verified models. Frontend health checks its static server. The Compose
dependency waits for backend health. Uvicorn and Nginx receive normal container
stop signals; Compose allows 20 seconds to stop.

## Dependency and portability boundary

`requirements/linux-py312.in` lists exact direct serving dependencies. The
Linux lock was generated from actual Linux x86-64/Python 3.12 wheels using
`tools/lock_linux_deployment.py`, then installed with `--require-hashes` in a
fresh temporary Linux container. `pip check` passed there and in the backend
image. This verifies the specified architecture only. The CPU-only XGBoost
package avoids the GPU communication dependency but still needs the exact
frozen-model replay check on every target platform.

The current loader derives its trusted project root from the source layout.
The image deliberately places `src/queueless` at `/opt/queueless/src/queueless`
and the tracked Phase 3D protocol at `/opt/queueless/configs/evaluation/`.
Changing that layout requires a separately verified loader change. A missing
artifact bundle fails before joblib deserialization and leaves readiness false.

## Remaining release boundaries

The Phase 6A serving guard withholds raw service probabilities when they
conflict with standalone restricted Y15 or fail validation. The separate
interval model is assessed independently; no frozen prediction is modified.
Development validation found 2,946/9,112 standalone violations, with 6,166
guarded probabilities available. This policy applies to local container
responses too. It is a safe presentation rule, not evidence of real-world
accuracy or a substitute for the remaining production security work. See
CROSS_MODEL_CONSISTENCY.md.

There is no public hosting, TLS edge, per-user operator identity or audit,
distributed rate limiting, database backup/restore policy, data retention
policy, live feed, real-world validation, or future-state forecast here. The
operator UI route may be visible locally, but its protected API functions are
disabled without a server token. Do not expose this Compose profile publicly.
