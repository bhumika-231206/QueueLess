# Phase 5 frontend verification (2026-12-15 IST)

## Scope and evidence

The five routes are landing (`/`), customer discovery (`/dashboard`), measured
location detail (`/locations/:id`), token-gated operator analytics (`/operator`),
and research transparency (`/research`). The research page cites the tracked
Phase 3A, 3B, 3C, 3D, model, dataset and backend reports. Its curated values
are checked against tracked evidence JSON by tests. No raw ID/OOD outcomes are
opened by the frontend, and no models or datasets were changed.

The research set is synthetic: 97,238 observations, 700 runs, 35 configurations
and seven scenario families. Validation Y15 MAE was 0.6638 min for queue-state,
0.7479 for workload, 0.4858 for forest and 0.4892 for preselected XGBoost.
Neither residual hybrid improved XGBoost validation MAE (0.4928 and 0.4917).
The queue-state hybrid reduced raw clipping from 32.54% to 24.50%. Protected
XGBoost Y15 MAE was 0.5089 min on ID and 0.5605 on OOD; these are separate from
validation. The frozen primary XGBoost-minus-queue-state comparison met its
predeclared practical threshold in both observed synthetic test partitions.
Forest's numerically lower test MAE did not change the preselected candidate.

The separate interval model reached 89.94% validation, 89.63% ID and 87.84%
OOD coverage against a nominal 90%. Nonempty queues had lower coverage; there
is no customer-level guarantee. Coherent service probabilities removed observed
horizon-ordering violations (validation 3,256 to zero; ID 3,330 to zero; OOD
3,741 to zero), while Brier differences were small and mixed. The UI identifies
the interval-associated point model separately from standalone XGBoost. These
results do not establish real-world accuracy, future-state forecasting, or
coverage for an individual customer. Abandonment is not modeled as a competing
event. Source details and methodology are in `PHASE3A_REPORT.md` through
`PHASE3D_REPORT.md`, `PHASE3D_EVIDENCE.json`, `MODEL_CARD.md` and `DATASET_CARD.md`.

## Verification

| Check | Measured result |
| --- | --- |
| Environment | Node 26.15.0; npm 11.21.3 |
| Frontend typecheck, Biome lint and format | Passed; 34 files checked by Biome |
| Vitest | 39 passed in six files |
| Playwright Chromium | Six browser workflows passed |
| Backend pytest | 350 passed; four warnings (one Starlette/httpx deprecation, three scikit-learn `C` warnings) |
| Backend Ruff lint and format | Passed; 172 Python files formatted |
| `pip check` | No broken requirements |
| Windows Python 3.12 hash lock | Offline hashed wheel dry run resolved all locked packages; no installation |
| npm dependency tree | `npm ls --all --omit=optional` exited 0 |
| npm registry audit | Zero vulnerabilities |
| Frozen hashes | Four research dataset files, ten candidate artifacts and Phase 3D protocol matched tracked SHA-256 |
| Git whitespace | `git diff --check` passed |

The first sandboxed full Vitest attempt could not spawn worker processes
(`EPERM`). The authorized elevated rerun passed all 39 tests. An earlier hash
verification command had PowerShell quoting error; its corrected read-only
rerun matched every expected hash. No scientific protocol or frozen file was
changed to resolve either issue.

The Chromium suite covered landing navigation, seeded fictional location
discovery and explicit synthetic prediction, interval association, authorized
synthetic analytics and exit, controlled real-only ingestion form behavior,
backend 503 handling, research evidence and charts, mobile navigation and
keyboard skip link. It used a disposable SQLite database and test-only token.
Real ingestion was intercepted in a controlled fixture; no real operational
record was written. Screenshots contain no credentials or browser traces.

## Bundle and accessibility

Vite 8.4.3 production build passed. Reported sizes are pre-compression / gzip:

| Asset | kB / gzip kB |
| --- | --- |
| Initial JavaScript | 437.79 / 132.88 |
| CSS | 28.38 / 6.30 |
| Research route | 17.54 / 5.67 |
| Research charts | 9.31 / 3.40 |
| Operator route | 12.37 / 4.00 |
| Analytics view | 27.30 / 8.37 |
| Shared deferred Recharts bar chart | 436.04 / 123.25 |

Research and operator charts are route-lazy. No polling was added. The browser
checks covered a 390 px mobile viewport, keyboard skip link and no horizontal
overflow on the research route. Semantic landmarks, visible focus, reduced
motion rules, form labels, screen-reader state announcements and chart text
alternatives were reviewed. This is not a full WCAG audit; automated contrast
or screen-reader testing across all assistive technologies was not performed.

Screenshots (ignored local artifacts):

- `artifacts/frontend/screenshots/landing-desktop.png`
- `artifacts/frontend/screenshots/landing-mobile.png`
- `artifacts/frontend/screenshots/dashboard-mobile.png`
- `artifacts/frontend/screenshots/location-prediction-desktop.png`
- `artifacts/frontend/screenshots/operator-synthetic-analytics.png`
- `artifacts/frontend/screenshots/research-desktop.png`
- `artifacts/frontend/screenshots/research-mobile.png`

## Remaining deployment blockers

The customer status API has no real live feed or measured cafeteria validation;
the fictional snapshot is explicitly historical synthetic data. The shared
operator token is unsuitable as per-user production authentication. Production
use needs operator identity and audit, TLS, cross-worker rate limiting, database
backup, deployment configuration, monitoring and a permitted real-world pilot.
Future arrival forecasting and visit recommendations remain unimplemented.
Playwright currently covers Chromium only. No deployment, commit or push was made.
