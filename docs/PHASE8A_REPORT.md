# Phase 8A — Static portfolio feasibility audit

**Scope:** publication HEAD `d0d45fe`; read-only application audit. No application, model, dataset, or frozen evidence changed. Existing Phase 7 failures remain preserved; no protected test outcomes were opened.

## Decision

**GO for Phase 8B implementation of a reduced static portfolio; NO-GO for public release until rights and build gates pass.** The full FastAPI, SQLite, model-serving and operator application stays local. A static site cannot provide live inference, current queue measurements, operational ingestion or private analytics. The valid 909.359-second 0.1-vCPU C6B2 benchmark failed responsiveness (health P95 4,840 ms; readiness P95 4,715 ms; five probe timeouts). The 0.25-vCPU three-minute diagnostic does not reverse that full-stack NO-GO. See `PHASE7C_CHECKPOINT.md` and `PHASE7C_EVIDENCE.json`.

## Existing application

`frontend/src/app/App.tsx` uses `BrowserRouter` for `/`, `/dashboard`, `/locations/:id`, `/operator`, and `/research`; operator and research pages are lazy loaded. Landing, dashboard, location detail, snapshot and prediction panels, shared UI, Zod contracts, React Query and the Recharts research visualizations are reusable. The research page uses a curated display subset from `researchData.ts`, not raw protected outcomes. Dashboard and location pages fetch locations and queue status; the prediction panel POSTs the four arrival-time features to `/api/v1/predictions/current`. The operator page fetches protected analytics and can POST observations. `VITE_PUBLIC_DEMO` disables its UI in a public demo, but alone is not a static security boundary. The API client defaults to `/api/v1`; unchanged customer pages would fail on GitHub Pages. Repository-relative research document links would also need publication-safe targets.

## Proposed static architecture

Add a build-selected `portfolio` mode with a small, versioned public **curated JSON manifest** and Zod-validated read-only adapter. Keep the existing API adapter and local mode intact. Static pages should reuse UI/chart components but omit the operator route, token form, ingestion code, API calls, and any simulated liveness/readiness claim from the static bundle. Label each state and output “precomputed synthetic example”; never compute freshness against the visitor's clock or call a fixed state current.

An explorer should cover all existing `ScenarioKind` families: quiet afternoon, normal weekday, lunch rush, understaffing, counter breakdown, arrival burst and weekend. Select among fixed, documented states and scenario summaries. Do not pretend to run QueueSim or the models in the browser. Unsupported combinations must say “no precomputed result” rather than interpolate, forecast, or fabricate. Scenario assumptions and fictional snapshots are not measured real-world demand.

In Phase 8B, generate predictions **offline using the frozen hash-verified serving models**, pinned synthetic input manifest, shared feature transformation and existing consistency guard. No research test outcomes or individual research rows are needed. Record exact input/UTC time, scenario and seed where applicable, generator revision, model/feature/guard digests and output digest. Verify replay and review exported rows. Publish only approved JSON values and labels, never joblib files, serving ZIPs, datasets or secrets. This is a proposal; Phase 8A generated no predictions.

Preserve standalone XGBoost restricted Y15 (0–15 minutes) separately from the interval-associated point and its own nominal 90% bounds. Show service-start probabilities only when the existing guard marks them available; `null` means unavailable, never zero. Keep guard reason, model identities, missingness, synthetic-only evidence, nonempty-queue interval undercoverage, abandonment limitation and lack of individual coverage guarantee. Guard passage does not establish accuracy. Reuse the semantics of `frontend/src/api/contracts.ts` in a stricter static manifest schema.

## GitHub Pages and publication

For a project site, set Vite `base` to `/<repository>/` (use `/` only for a root site). Current `BrowserRouter` deep links need a tested strategy: prefer `HashRouter` in portfolio mode or a verified 404 fallback. Test direct navigation and refresh. Prefix assets, favicon, manifest fetches and document links correctly; link research source documents to public repository blobs or explicitly published copies. Publish only `frontend/dist` via a narrowly scoped, commit-pinned Pages Actions workflow. Give `pages: write` and `id-token: write` only to the deploy job, protect the deployment environment, and provision no model/data/secrets in public CI. Local checks are not hosted verification. See [GitHub Pages workflow guidance](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site), [Vite base guidance](https://vite.dev/guide/static-deploy), and [Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits). Pages must remain an educational portfolio, not a commercial SaaS hosting workaround.

## Rights, privacy and blockers

`LICENSE_REVIEW.md` grants MIT to QueueLess source/documentation and approves six fictional screenshots for this repository; it excludes model binaries and datasets. `CLOUD_MODEL_AUTHORIZATION_REVIEW.md` does not authorize model transfer or redistribution. A static build need not transfer models to GitHub if outputs are generated locally, but **public release of derived prediction outputs still requires an explicit owner rights decision** and review of applicable dependency notices. Do not deserialize models in public CI. Curated JSON must contain no personal identifiers, private paths, operator credentials, protected records or misleading real-data labels. Review transitive frontend notices before distribution.

## Minimal Phase 8B work and acceptance

Proposed files: `frontend/src/portfolio/{data,adapter,ScenarioExplorer}.ts(x)`, versioned `frontend/public/portfolio/*.json`, mode-specific router wiring, Vite base/mode configuration, focused unit/browser tests, a local offline generator/verifier under `tools/`, a Pages workflow, and mode-specific documentation. Exact filenames may be refined.

Accept only when all seven families work; every result has a trusted input/output receipt and deterministic replay; schema and unavailable states validate; the static build makes no `/api/v1` calls and contains no operator functionality, binaries, datasets, secrets or private paths; project-path assets and deep links work; rights/notice decisions are recorded; full-stack behavior and existing tests remain intact; frontend typecheck/lint/format/unit/build/browser checks and backend regression pass. Phase 8A authorizes no deployment.
