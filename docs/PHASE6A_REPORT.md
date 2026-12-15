# Phase 6A local container verification

Date: 2026-12-15 IST. Base commit: `3c74ab2`. No commit, push, deployment or
Docker resource-setting change was made. Local Docker Engine 29.10.1,
Compose 5.8.1, Linux x86-64, 16 logical CPUs and 7.461 GiB daemon memory were
available. The three base images were pinned by SHA-256 digest.

## Implemented

- Multi-stage, non-root backend and frontend images; same-origin Nginx proxy.
- Hash-locked Linux/Python 3.12 serving dependency set: 27 resolved wheels.
- Trusted eight-file deployment bundle with pinned metadata and model hashes.
- Read-only artifact mount, persistent SQLite volume, loopback-only frontend
  binding, independent backend readiness and static frontend health.
- Explicit schema initialization and fictional demo seeding; no startup seed.
- Read-only Prompt #033B audit in `CROSS_MODEL_CONSISTENCY.md`.

The Windows and Linux locks are separate. The Linux build uses CPU-only
XGBoost 3.4.1; its frozen artifact output matched the Windows output exactly
for the controlled synthetic state. The Docker image preserves the source
layout expected by the current trusted artifact loader.

## Actual local checks

| Check | Result |
| --- | --- |
| Compose configuration | Valid |
| Fresh Linux wheel install with `--require-hashes` | Passed; `pip check` passed |
| Backend multi-stage build | Passed; image 727,133,809 bytes |
| Frontend multi-stage build | Passed; image 102,513,208 bytes |
| Staged serving artifacts | Eight files plus Phase 3D protocol verified |
| Backend missing-artifact check | Rejected before deserialization |
| Container replay | Y15 6.548007488250732; interval point 4.867127418518066; P5 0.01617678215289209; P15 0.017703400282081727; P30 0.01770340289132033 |
| Local readiness, static `/`, `/research` | HTTP 200 |
| Synthetic demo source | `synthetic`; freshness `synthetic_demo` |
| Operator analytics and ingestion without token | HTTP 403 each |
| SQLite persistence after backend restart | Readiness returned; fictional observation ID unchanged |
| Network and process settings | Only `127.0.0.1:8080` published; backend internal; UID 10001 and 101; both root filesystems read-only |
| Focused artifact and frozen-inference pytest | 14 passed; one existing Starlette/httpx deprecation warning |
| Existing smoke test | 1 passed |
| Ruff lint and format, host `pip check`, Git whitespace | Passed; 180 Python files already formatted |

`docker stats --no-stream` sampled the backend at approximately 131.5 MiB idle
and a maximum sampled **148 MiB** during a 30-request synthetic replay. The
frontend sampled approximately 4.4 MiB idle and a maximum **5.156 MiB**.
The 30 serial loopback requests completed in **1.69 seconds** including
PowerShell client overhead; this is not an inference latency benchmark or a
peak-memory guarantee. The largest sampled backend CPU reading was 104.95%
on Docker's multi-core percentage scale. Image sizes are uncompressed Docker
image accounting, not transfer sizes.

The first `queueless.storage init` attempt used the CLI's default relative
path and failed on the intentional read-only root filesystem. Passing the
mounted database path succeeded; documentation now uses that exact command.
The first PowerShell host smoke script hit `Invoke-WebRequest` compatibility
errors; `curl.exe` confirmed the static and unauthorized routes. An exact
PowerShell floating-point comparison rejected a replay; a numeric-tolerance
rerun completed 30 requests without divergence. The first sandboxed focused
pytest run could not access its temporary directory; the authorized rerun
passed both new artifact-safety tests. The final focused run also included
existing frozen-inference tests: 14 passed with one existing warning. Ruff
lint and format, host `pip check`, and Git whitespace checks passed. The full
backend and browser suites were not rerun in this bounded container stage;
Phase 5D's recorded counts remain historical evidence.

The local stack was stopped with `docker compose down`; the named SQLite volume
and built images remain. No real observation was created.

## Approved consistency-guard follow-up

The original audit and its receipts above remain as historical evidence. The
approved serving change checks ordered finite service probabilities and the
necessary Y15 feasibility bounds with 1e-9 minute slack. It retains both
frozen point models and the interval associated only with its own point.
When the standalone point conflicts, the API sends `service_probabilities:
null` and an explicit withheld reason; interval-point consistency is reported
separately. The local frontend renders an unavailable state, never 0%.
`CROSS_MODEL_GUARD_EVIDENCE.json` records the validation-only audit: 2,946
standalone violations, 2,905 interval-point violations, 2,315 joint
violations, and 6,166 guarded probability values available among 9,112
validation arrivals. This serving policy does not alter the frozen Phase 3D
evaluation or establish accuracy for the remaining predictions.

Final follow-up verification: **361 backend tests passed** (four existing
dependency warnings), **41 frontend unit tests passed**, and **six Chromium
workflows passed**. Frontend typecheck, Biome lint, production build and both
Docker image rebuilds passed. Local readiness, landing and research routes
returned HTTP 200. The fictional queue-4 demo returned unchanged Y15
6.548007488250732 and separate interval point 4.867127418518066 with
probabilities null; the explicit reason was `standalone_point_incompatible`.
Two controlled Windows/Linux cases (one withheld, one available) matched
exactly for points, interval bounds, availability and visible probabilities.
The guarded location screenshot was captured at
`artifacts/frontend/screenshots/location-prediction-desktop.png`.
New backend/frontend image sizes were 727,147,277/102,517,900 bytes.
Point-in-time Docker samples showed backend 146.3–151.7 MiB and frontend
4.949–5.977 MiB during follow-up checks; these are **not peak** measurements.
The loopback stack was stopped without removing its SQLite volume.

## Blockers and limits

The Prompt #033B audit confirmed a genuine disagreement between independent
point and probability models. The example probabilities imply Y15 at least
14.742082 minutes, while standalone XGBoost returns 6.548007 minutes. Of
9,112 permitted validation arrivals, 2,946 standalone predictions violate
the probability-implied feasible range. No test outcomes were accessed, and
no frozen model was changed. Public presentation of the combined outputs was
blocked in the original audit. The approved local serving guard addresses
the contradictory public combination; it does not resolve production security,
trusted artifact distribution, or real-world validation requirements.

A fresh checkout does not contain the ignored eight-file model bundle. No
trusted distribution channel is established; clean-checkout full inference
or browser CI cannot yet be claimed. Linux verification applies to x86-64
only. Stage 6B CI and any external deployment remain unimplemented.
