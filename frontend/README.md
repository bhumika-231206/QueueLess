# QueueLess frontend (Phases 5A–5D)

## Static portfolio preparation (Phase 8C1)

From `frontend/`, run `npm.cmd run build:portfolio` after copying the exact
approved `../publication/portfolio_predictions_v1.json` into ignored
`../artifacts/portfolio/phase8b1/portfolio_predictions_v1.json`. The build
verifies its fixed SHA-256 and writes into ignored
`../artifacts/portfolio/site/`. The static site uses `/QueueLess/`
as its GitHub Pages project base; set `QUEUELESS_PAGES_BASE` to a different
`/<repository>/` only if the published repository name changes. The separate
`portfolio/index.html` uses a hash router, so direct navigation and refresh
work without a server rewrite. `npm.cmd run test:e2e:portfolio` previews the
staged build locally and runs five Chromium workflows.

The portfolio uses seven precomputed fictional arrival states. It never calls
FastAPI, performs live inference, offers operator access, or accepts new
measurements. The full-stack `npm.cmd run build` remains separate and does not
contain the private fixture. Project, research and Docker links target the
owner-confirmed repository URL and `main` documentation paths; that repository
is still private. Preparation of the exact fixture is authorized, but no Git
staging, commit, Pages deployment or public publication is authorized yet.

Run these commands in `frontend/` using the installed Node.js 26 LTS and
`npm.cmd` on Windows PowerShell. The existing npm configuration defaults to
offline; `--offline=false` is needed when installing from the registry.

```powershell
npm.cmd ci --offline=false --cache ..\.venv\npm-cache
npm.cmd run dev -- --host 127.0.0.1 --port 5173
npm.cmd run typecheck
npm.cmd run lint
npm.cmd test
npm.cmd run test:e2e
npm.cmd run build
```

Start the backend separately from the repository root:

```powershell
& .\.venv\Scripts\python.exe -m uvicorn queueless.api.app:app --host 127.0.0.1 --port 8000 --no-access-log
```

Vite proxies `/api` to `http://127.0.0.1:8000` by default. For a backend on
port 8001, set `QUEUELESS_DEV_API_TARGET=http://127.0.0.1:8001` in an ignored
`frontend/.env.local`, then restart Vite. `VITE_API_BASE_URL` defaults to the
relative `/api/v1`; an absolute HTTPS URL or local HTTP URL ending in
`/api/v1` is supported for explicit CORS deployments. Never place operator
credentials in `VITE_*` variables, source files or browser storage.

The landing page cites frozen synthetic Phase 3D results. The dashboard and
location page use only API-returned locations and snapshots. The operator
route loads separately and requires the backend shared token. The optional
fictional demo appears only after explicit backend seeding; its fixed timestamps
are old and it is not a live feed. The research route presents frozen Phase
3A-3D reports and evidence, with validation and protected tests kept separate.
The typed client validates responses at runtime, supports cancellation
and timeouts, retries transient GET failures once, and never retries POSTs.

Phase 5A used React 19, strict TypeScript, Vite 8, Tailwind 4, React Router 7,
TanStack Query 5, Lucide React, Zod 4, Vitest and Testing Library. Phase 5C
adds Recharts 3.11.3 for operator charts. Phase 5D adds Playwright 1.66.0 for
Chromium browser tests. Install its headless shell once with
`npm.cmd exec -- playwright install chromium --only-shell`. Browser tests start
a temporary SQLite backend with a test-only token on port 8013 and Vite proxy
on port 5175; both ports must be free. Screenshots are written under ignored
`artifacts/frontend/screenshots/`. The package lock records exact versions.

## Explicit synthetic demo setup

From the repository root, in a separate PowerShell window:

```powershell
& .\.venv\Scripts\python.exe -m queueless.storage --database .venv\phase5b_demo.sqlite3 init
& .\.venv\Scripts\python.exe -m queueless.storage --database .venv\phase5b_demo.sqlite3 seed-demo
$env:QUEUELESS_API_DB_PATH = (Resolve-Path .\.venv\phase5b_demo.sqlite3).Path
& .\.venv\Scripts\python.exe -m uvicorn queueless.api.app:app --host 127.0.0.1 --port 8001 --no-access-log
```

In `frontend/`, set the server-side proxy target to port 8001 as shown above,
then start Vite. Omit that setting for port 8000. Open
`http://127.0.0.1:5173/`. Never place operator credentials in `VITE_*`
variables, source files, or browser storage.

The explicit **Estimate for measured state** action uses the snapshot's recorded
UTC timestamp. Synthetic and stale inputs are labeled demonstration or historical
scenarios. Missing queue counts or zero/missing operational counters disable the
action; missing busy count stays missing. Changing the snapshot invalidates the
displayed prediction.

The standalone XGBoost estimate is a wait restricted to the first 15 minutes,
not an unrestricted wait or guarantee. The separate interval model has its own
point and bounds; those bounds never apply to XGBoost. Service-start probability
bars show cumulative 5, 15, and 30-minute horizons. Evidence is synthetic only;
interval undercoverage for nonempty queues and abandonment limitations are
described in `docs/MODEL_CARD.md`. The location directory uses a five-minute
cache; statuses use a 30-second cache and manual refresh. Dashboard status
requests are limited to four in flight. No automatic polling runs.

## Operator access and analytics

Before starting the backend, set a unique token of at least 32 characters in
the **server process environment only**. This PowerShell prompt hides input and
avoids a literal secret in command history:

```powershell
$secureToken = Read-Host 'Operator token (32+ characters)' -AsSecureString
$tokenPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureToken)
try { $env:QUEUELESS_API_OPERATOR_TOKEN = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($tokenPointer) }
finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($tokenPointer) }
& .\.venv\Scripts\python.exe -m uvicorn queueless.api.app:app --host 127.0.0.1 --port 8001 --no-access-log
```

Run that command from the repository root and use the same token in the masked
`/operator` access screen. Keep it out of `VITE_*`, `.env.local`, URLs, Git,
screenshots and browser storage. The token is sent only in `Authorization:
Bearer` headers. Exit or navigate away to clear page memory and private query
responses. The backend returns 403 when operator access is disabled and 401 for
an incorrect token. Rotation requires replacing the server secret and
restarting all workers; see `docs/API.md`.

Historical analytics accepts UTC start and end times within 31 days and at most
1,000 buckets of 15, 30 or 60 minutes. The charts show observed bucket summaries,
preserve missing buckets and include exact text tables. Overall counter
utilization and queue statistics are observation-weighted, not time-weighted.
Synthetic and real locations remain separate. The ingestion form lists only
active real locations and requires an anonymous provenance UUID and explicit
confirmation. It stores no names, contact details or facial identities and
never retries a POST automatically. No real measurements are seeded by the
frontend or this documentation. This shared-token workflow is suitable only
for controlled local use; it lacks per-user identity, individual revocation and
durable audit. Use TLS for remote access.
