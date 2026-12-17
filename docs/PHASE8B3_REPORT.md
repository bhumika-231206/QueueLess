# Phase 8B3 — Static portfolio integration verification

**Status:** local verification complete on publication HEAD `d0d45fe`; no publication or deployment. This stage kept the pre-existing Phase 7 and Phase 8 work and its failed cloud benchmark evidence intact.

## Production and browser checks

`npm.cmd ci` used the committed lockfile and the configured registry: 160 packages installed, 167 audited, zero reported npm vulnerabilities. The lockfile SHA-256 remained `91aff720ebd60ff5963a029cb950cc98067249945d78a744685e57d5ebb016ab`. `npm.cmd run build:portfolio` built seven ignored files under `artifacts/portfolio/site/`; the copied fixture and ignored source fixture both have SHA-256 `054a9a89366ebdedeb24ef5f9869e2884baf1d2205ea3648054fa6d90c120135`. The main JavaScript chunk is 380,229 bytes (118.06 kB gzip); the deferred research-chart chunk is 442,242 bytes (125.08 kB gzip).

The original four Chromium portfolio workflows served the **actual production build** from `http://127.0.0.1:5189/QueueLess/`, without FastAPI. They covered all seven fixture states and exact displayed point/interval values; one available and six withheld probability examples; separate model identities; research charts and limitations; local documentation link targets; direct hash-route access, refresh, back/forward and unknown-route handling. Desktop, tablet and mobile viewports had no detected horizontal overflow; keyboard skip navigation had a visible focus outline. Browser-observed requests stayed on the local static origin; there were no operational API calls or unexpected external requests. This is local Chromium evidence, not GitHub-hosted Pages verification or a comprehensive accessibility audit.

One intermediate browser-test run failed because the new viewport test tried to click a desktop navigation link while the mobile menu was closed. The test was corrected to navigate directly to the research hash route for its chart-overflow check; the final four-workflow run passed. No application behavior or research result was changed to resolve that test error.

Six actual screenshots remain ignored in `artifacts/portfolio/screenshots/` for publication review: `landing.png`, `scenario-explorer.png`, `probabilities-available.png`, `probabilities-withheld.png`, `research.png`, and `mobile.png`. Their sizes and SHA-256 digests are in [PHASE8B3_EVIDENCE.json](PHASE8B3_EVIDENCE.json). A narrow static-only research call-to-action now says “Explore fictional scenarios”; the full-stack route keeps its existing wording.

## Regression and integrity

Frontend TypeScript typecheck, Biome lint/format, 49 unit tests, the portfolio production build, full-stack production build, and six existing full-stack Chromium workflows passed. The four focused Python fixture tests passed with one existing Starlette deprecation warning. Their first invocation failed because the shared virtual environment resolved its editable package in the original workspace; rerunning with this clone's `src` on `PYTHONPATH` passed. No application source in the original workspace was changed.

The tracked Phase 3A–3D evidence, Phase 3D protocol and research revision map match `HEAD` byte-for-byte. The protocol SHA-256 is `8486aced37f4eb2ce18497f32871e29f3b8b0b8951d4493b1a1e1c5ae1547ff9`. The trusted eight-file serving archive passed member verification, and all eight local files match the tracked serving manifest. The research dataset manifests and referenced files are absent from this publication clone, so their bytes could not be independently rehashed here; previously recorded identity receipts remain unchanged. No protected test outcomes were opened.

The seven-file static output contains no source maps, model binaries, archives, research datasets or databases. A scan of every generated HTML, CSS, JavaScript, JSON and SVG asset found no private filesystem path, credentials, operator token/storage path, `/api/v1` reference or model serialization reference. Static output and screenshots are ignored by Git. `git diff --check` passed with only a pre-existing CRLF normalization warning for `docs/PROGRESS.md`.

## Manual local preview

From the publication repository root in PowerShell:

```powershell
Set-Location .\frontend
npm.cmd ci --offline=false --fetch-retries=2 --fetch-retry-maxtimeout=15000
npm.cmd run build:portfolio
npm.cmd exec -- vite preview --mode portfolio --host 127.0.0.1 --port 5189 --strictPort
```

Open **http://127.0.0.1:5189/QueueLess/**. The command only serves the ignored local build. Stop it with Ctrl+C.

## Decision and remaining gates

**GO for Phase 8C publication acceptance review; NO-GO for publication now.** The owner still needs to authorize publishing the model-derived fixture outputs and approve the final static-asset inventory and applicable notices. GitHub Pages behavior, hosting workflow and public links remain unverified until a separately authorized deployment. The static examples do not establish real-world accuracy, individual-level interval coverage, probability calibration or live forecasting; the Phase 7 full-stack cloud responsiveness failure remains open.

## Research results control follow-up

A later visual review found that **Explore measured results** did not scroll in the static portfolio. The shared Research page used `href="#results"`; under `HashRouter`, this replaced the route hash instead of navigating to the `id="results"` section. It was changed to a native button that focuses the measured-results section and calls `scrollIntoView`, using automatic scrolling when reduced motion is requested. The same control works under the full-stack `BrowserRouter`. The visual classes and research content were preserved.

A source scan found no other fragment navigation in the static edition. The full-stack skip link to `#main-content` remains under `BrowserRouter` and its existing keyboard browser workflow passed previously. The portfolio's route links and mobile navigation remain covered by Chromium workflows. A focused Chromium test now checks pointer activation, keyboard Enter, focus, viewport visibility and unchanged `#/research` routing. The rebuilt production portfolio passed **5 Chromium workflows**; the focused full-stack Research workflow also passed. Frontend typecheck, lint, format, **49 unit tests**, both production builds and `git diff --check` passed. The frozen fixture SHA-256 remained `054a9a89366ebdedeb24ef5f9869e2884baf1d2205ea3648054fa6d90c120135`. No model, dataset, research-evidence or Phase 7 failure record changed. See the additive `research_results_control_followup` record in the evidence JSON.
