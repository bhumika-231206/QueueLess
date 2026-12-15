# Phase 6C — safe local demonstration

Date: 2026-12-15 IST. Base commit `b2366dc` was clean. No commit, push, model
training, recalibration, frozen research change, public deployment or binary
upload occurred. [Evidence JSON](PHASE6C_EVIDENCE.json) records exact values.

## Delivered

- Explicit synthetic-only Compose override with loopback Nginx, private backend
  network, no operator token, read-only model mount, persistent SQLite, non-root
  and read-only containers. Separate local operator override has its own volume.
- Original two-snapshot fictional demo retained unchanged. New opt-in,
  deterministic 20-snapshot fictional history has varying queue, operational
  and busy counter counts and explicit partial/unavailable measurements.
- Local versioned ZIP release transport for exactly eight frozen serving files.
  The tracked manifest governs allowlisted paths and SHA-256 checks before
  provisioning; no archive content is deserialized by the tool.
- Container Chromium testing found and fixed a real deployment defect: Nginx
  served JavaScript as `text/plain`. It now serves `application/javascript`.

## Verification and measurements

| Check | Actual result |
| --- | --- |
| Git clean checkout of committed Phase 6B | `b2366dc`, clean; ignored models and research dataset absent |
| Artifact-free backend in that checkout | **358 passed, 8 deselected, 4 dependency warnings**, 91.89 s |
| Frontend in that checkout | Fresh local-cache `npm ci` added 160 packages; typecheck, lint, format, **41 unit tests**, build passed |
| Local full backend after Phase 6C changes | **373 passed, 5 warnings**, 99.89 s |
| Frontend after Phase 6C changes | Typecheck, lint, changed-file format, **41 unit tests**, build passed |
| Chromium against public Compose demo | Five applicable workflows passed; no operator token present |
| Chromium against separate local operator Compose | Existing authorized analytics and new rich-history workflow passed |
| Trusted release archive | **130,658 bytes**, SHA-256 `9bf6f07cf0ab74c4a1c48d5cc6ebaeec043d6744dc7197f8e2083d8fdec7313b`; eight files |
| Archive provisioned into isolated checkout | All eight file hashes and frozen protocol verified before model use |
| Cold Compose readiness | 6.408 s after `down`, using cached images and initialized volume |
| Warm restart readiness | 3.891 s |
| Final image sizes | Backend 727,151,867 bytes; frontend 102,517,931 bytes |
| One sampled memory reading | Backend 147.1 MiB; frontend 4.336 MiB, after Nginx fix; not a peak |
| Warm HTTP latency sample | Five singles: median 46.998 ms; five batches of 32: median 58.252 ms per batch |

The first startup timer used PowerShell `Invoke-WebRequest`, which did not
detect readiness although `curl.exe` returned HTTP 200. The measured times
above use `curl.exe`. The first container browser run failed all five tests
because Nginx omitted MIME types. After that fix, four passed and one failed
because a test assumed only one demo location. The test now selects the
preserved fixed location explicitly; five passed. These failed attempts were
not counted as successes.

The public profile returned 403 for analytics and ingestion. Missing or
corrupted temporary model mounts returned readiness 503 with model unavailable
and database available. A missing database returned 503 with model available.
The fixed synthetic prediction replayed standalone Y15 6.548007488 minutes,
separate interval point 4.867127419 minutes, and withheld incompatible
probabilities. Docker inspection showed backend only on an internal network,
and the host port bound to `127.0.0.1`. The optional history remained present
after restart. Dataset identity and all eight model hashes were reverified;
protected ID/OOD outcomes were not inspected.

Screenshots are ignored local files under `artifacts/frontend/screenshots/`:
`landing-desktop.png`, `dashboard-desktop.png`, `dashboard-mobile.png`,
`location-prediction-desktop.png`, `research-desktop.png`, and
`operator-rich-synthetic-analytics.png`. The existing mobile landing and
research screenshots were also refreshed. No token appears in the operator
analytics screenshot.

## Boundaries

The clean checkout reused the existing Windows virtual environment through
`PYTHONPATH`; it did **not** perform a fresh Windows hash-lock installation.
The release archive has no public trusted distribution channel. Its SHA-256
receipt is a local integrity record, not a signature. Browser container checks
were performed on Windows with Linux containers; GitHub-hosted CI did not run.
The memory and latency values are small local samples, not capacity or peak
guarantees. Synthetic history is historical fiction, not a live feed or
real-world predictive evidence. TLS, per-user identity/audit, distributed rate
limits, backup/retention, and real-world validation remain release blockers.
