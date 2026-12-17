# Phase 8B2 — Interactive static portfolio frontend

**Status:** implemented and verified locally on publication HEAD `d0d45fe`. No GitHub Pages deployment, fixture publication, model change or research-data access occurred.

## Architecture and behavior

The portfolio has a separate Vite HTML entry and React `HashRouter`; it builds with `npm.cmd run build:portfolio` into ignored `artifacts/portfolio/site/`. The normal full-stack entry, API client, operator route and local build remain separate. The portfolio bundle imports only shared UI, research display components/charts and a read-only fixture adapter. It has no API client, authentication form, ingestion control or live prediction path. The full-stack `frontend/dist/` contains no portfolio fixture.

The build reads the ignored Phase 8B1 fixture and fails if its SHA-256 differs from `054a9a89366ebdedeb24ef5f9869e2884baf1d2205ea3648054fa6d90c120135`. The browser fetches that fixed asset under Vite's `/QueueLess/` base, caps it at 64 KB, checks its SHA-256, and validates its strict versioned Zod contract. Missing, malformed, oversized or incompatible data produces an error state without substitute predictions. The original staged fixture was not changed.

The explorer offers all seven precomputed fictional states with keyboard-operable buttons, recorded UTC inputs and source labels. It presents standalone XGBoost restricted Y15 separately from the interval-associated point and bounds. For the single available example it shows the original 5/15/30-minute probabilities; for six withheld examples it shows **Unavailable** and the unchanged `standalone_point_incompatible` reason. No withheld value becomes zero. The research route reuses frozen display figures and lazy Recharts components. The landing and footer state that this edition is static and synthetic. The owner-confirmed repository URL links to the full project, the existing `docs/PHASE3D_REPORT.md`, and the existing `docs/DEMO_GUIDE.md` on `main`; the repository remains private pending publication.

## Actual verification

| Check | Result |
| --- | --- |
| TypeScript typecheck; Biome lint and format | Passed |
| Frontend unit suite | 49 passed, 8 files; 7 new portfolio tests |
| Portfolio Chromium workflows | 2 passed: seven-scenario/guard/research workflow and mobile/refresh/operator-isolation workflow |
| Existing full-stack Chromium workflows | 6 passed after explicitly setting the existing Python interpreter and publication-clone `PYTHONPATH` |
| Full-stack production build | Passed; main JS 439.82 kB (gzip 133.34 kB) |
| Portfolio production build | Passed; main JS 380.21 kB (gzip 118.05 kB), CSS 21.33 kB (gzip 5.33 kB), deferred research chart 442.24 kB (gzip 125.08 kB) |
| Staged fixture hash in build | Exact expected SHA-256 |
| Static JS scan | No `/api/v1`, operator-token, ingestion, analytics, browser-storage or model-binary references found |
| Portfolio output inventory | Seven files: HTML, favicon, fixture JSON, CSS, three JS chunks |
| Git whitespace check | Passed |

The first attempt to run the existing browser suite failed because the publication clone has no `.venv`; the unchanged suite passed after using the existing installed interpreter with `PYTHONPATH` pointing to this clone. The first static build also exposed missing Tailwind classes; explicit source scanning fixed it before final verification. An initial static output inside `frontend/dist/portfolio` was removed after verifying its exact ignored path; the final output is isolated under `artifacts/portfolio/site/`. No backend regression was run in this frontend-only stage.

The portfolio skip control focuses the main landmark without changing the hash route; the mobile Chromium workflow verifies keyboard activation. A final formatter check caught a browser-test line wrap, which was corrected. The subsequent format check passed.

## Limits and next gate

The portfolio does not run QueueSim or model inference in the browser, accept arbitrary scenario inputs, show live queue measurements, provide forecasts, or grant operator access. Its examples are illustrative, not scenario-family accuracy evidence. The nominal interval has conditional undercoverage, and a passing probability guard does not establish calibration or accuracy. The project links cannot be publicly accessed until the owner makes the repository public.

**GO for Phase 8B3 verification and publication-readiness work. NO-GO for upload or deployment.** Before any public release, the owner must authorize publishing these model-derived outputs, review applicable notices, and approve the final static asset inventory and Pages workflow. All Phase 7 failed cloud evidence remains preserved.
