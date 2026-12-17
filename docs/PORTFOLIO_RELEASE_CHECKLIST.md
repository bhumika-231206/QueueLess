# Static portfolio publication acceptance checklist

**Status: selective staging authorized; commit and public publication not authorized.** The owner authorized the exact seven-example fixture, notices, six static screenshots, static-only configuration hunks, the verified API change and archival of the trusted workflow. A checked box is an explicit decision, not inferred from the MIT source license. Phase 8C3 permits selective staging and local verification only.

**Owner authorization (Phase 8C1):** "I authorize public distribution of the six listed categories of QueueLess materials, subject to third-party licensing and final release checks. Model binaries, datasets, trusted archives, private backups and credentials must remain private. Proceed with release preparation, but do not publish yet." This authorizes preparing the exact fixture at the proposed trackable path, subject to the final checks below. The current instruction does not enumerate the six categories individually; no additional artifact category is inferred from that phrase.

## Owner decisions

- [x] I authorize preparation for public distribution of the **seven exact model-derived fictional prediction outputs** in fixture SHA-256 `054a9a89366ebdedeb24ef5f9869e2884baf1d2205ea3648054fa6d90c120135`, subject to third-party licensing and final checks.
- [x] I authorize preparing that exact fixture at `publication/portfolio_predictions_v1.json`. It remains untracked and unpublished; separate staging, commit and publication instructions are still required.
- [x] I approve staging the exact third-party notice, including legitimate upstream attribution. Public deployment still requires separate approval.
- [ ] I approve the static site disclosures: seven curated synthetic examples, no live inference, no real-world accuracy claim, no individual interval guarantee, and six withheld probability examples.
- [x] I approve staging the six verified static screenshots and static publication documentation for final review. Publication remains pending.
- [ ] I approve enabling the repository variable `QUEUELESS_PORTFOLIO_PUBLICATION_APPROVED=true`, setting the protected `github-pages` environment and manually dispatching the Pages workflow with the exact fixture hash. This authorizes a public deployment only after a separate explicit instruction.

**Separate decisions:** no permission to redistribute the eight trained model files, serving archive or research datasets follows from the above. Those assets stay ignored and require their own rights, notice and upload review. No model deserialization is needed in Pages CI.

## Phase 8C2 pre-staging review

The [publication manifest](PUBLICATION_FILE_MANIFEST.md) records the Phase 8C2 proposal and the Phase 8C3 actual selective index. The Pages workflow requires the exact SHA-256 of both fixture and notice. The trusted self-hosted workflow is staged as a byte-preserving non-executable archive at `docs/workflows/trusted-verification.yml.txt`; no executable self-hosted workflow remains in the candidate index.

- [x] Approve the exact completed third-party notice, including legitimate upstream copyright/contact details; 35 occurrences, 22 unique addresses and 34 matching lines were reconciled against the earlier narrow-pattern count of 15.
- [x] Approve six static screenshots copied byte-for-byte to `docs/images/portfolio-*.png`; existing images remain separate full-stack captures.
- [x] Stage only static portfolio hunks of `frontend/package.json` and `frontend/tsconfig.json`; retain cloud hunks unstaged.
- [x] Include `src/queueless/api/app.py` and its paired test after full regression and fixture source-hash verification.
- [x] Archive the trusted self-hosted workflow non-executably outside `.github/workflows/`; do not register a public trusted runner.
- [x] Authorize the exact named selective staging list and isolated index-snapshot verification; no commit is authorized.

## Technical gates before publication

- [x] Preserve deferred Phase 7 work unstaged and review the named index with `git diff --cached --name-status`, `--stat` and `--check`. Final index inventory is in the Phase 8C3 report.
- [ ] Commit the approved exact fixture and completed third-party notices. The prepared workflow fails before upload if either is missing, untracked or the fixture hash differs.
- [x] Update the root README to distinguish the static Pages edition from the full-stack local Docker application; the intended Pages URL is explicitly marked undeployed.
- [x] Run npm CI, frontend checks, both builds and Chromium checks in an isolated export of the staged Git index. This is local candidate verification, not a committed or hosted checkout.
- [ ] Re-run the clean-checkout portfolio build and unit/browser checks after a separately approved commit. The current `d0d45fe` committed checkout lacks the portfolio entry point and build script.
- [x] Verify the **local candidate** contains only `index.html`, `favicon.svg`, the approved JSON, generated CSS/JS, `LICENSE.txt`, and `THIRD_PARTY_NOTICES.md`; scan it for secrets, API calls, model binaries, datasets and source maps. Recheck the final committed build before publication.
- [ ] Verify branch protection and the protected `github-pages` environment on GitHub before making the repository public; the archived trusted workflow must stay outside `.github/workflows/`.
- [ ] Confirm Pages source is GitHub Actions, the project base is `/QueueLess/`, the deployment environment has required reviewers, and the owner has approved any repository visibility change.
- [ ] After separately authorized deployment, verify the actual hosted landing, seven scenarios, guard, Research scroll button, direct hash routes, mobile navigation, notices and no operational API requests. Local Chromium is not hosted verification.

## Exact static publication inputs

The [Phase 8C2 manifest](PUBLICATION_FILE_MANIFEST.md) supersedes this provisional Phase 8C list for selective staging. It records every current path, mixed-file decision and excluded cloud experiment.

**Already tracked and required:** `LICENSE`, `frontend/package-lock.json`, `docs/PHASE3D_REPORT.md`, `docs/DEMO_GUIDE.md`, `docs/images/landing.png`, `docs/images/dashboard.png`, `docs/images/guarded-prediction.png`, `docs/images/operator-analytics.png`, `docs/images/research.png`, and `docs/images/mobile-dashboard.png`.

**Proposed source and test changes for review:** `.github/workflows/portfolio-pages.yml`, `frontend/package.json`, `frontend/tsconfig.json`, `frontend/vite.config.ts`, `frontend/portfolio-fixture-identity.ts`, `frontend/portfolio/index.html`, `frontend/src/styles.css`, `frontend/src/features/research/ResearchPage.tsx`, `frontend/src/portfolio/data.ts`, `frontend/src/portfolio/main.tsx`, `frontend/src/portfolio/PortfolioApp.tsx`, `frontend/src/portfolio/ScenarioExplorer.tsx`, `frontend/playwright.portfolio.config.ts`, `frontend/tests/portfolio.test.tsx`, `frontend/tests/portfolio.browser.ts`, `frontend/tests/portfolio.acceptance.ts`, `frontend/tests/e2e/customer.spec.ts`, `tools/generate_portfolio_fixtures.py`, `tests/unit/test_portfolio_fixtures.py`, `frontend/README.md`, `README.md`, and `docs/PROGRESS.md`.

**Proposed evidence and acceptance files:** `docs/PHASE8A_REPORT.md`, `docs/PHASE8A_EVIDENCE.json`, `docs/PHASE8B1_REPORT.md`, `docs/PHASE8B1_EVIDENCE.json`, `docs/PHASE8B2_REPORT.md`, `docs/PHASE8B2_EVIDENCE.json`, `docs/PHASE8B3_REPORT.md`, `docs/PHASE8B3_EVIDENCE.json`, `docs/PHASE8C_REPORT.md`, `docs/PHASE8C_EVIDENCE.json`, `docs/PORTFOLIO_RELEASE_CHECKLIST.md`.

**Staged, uncommitted and unpublished:** `publication/portfolio_predictions_v1.json`, `docs/PORTFOLIO_THIRD_PARTY_NOTICES.md`, and the six static screenshots. The approved Pages workflow is still disabled by its owner-variable and manual-dispatch gates.

**Excluded from the Pages artifact:** local `artifacts/` staging and screenshots, `artifacts/ml/`, `data/synthetic/`, databases, model ZIPs, `node_modules/`, source maps, operator secrets and backend code. Existing uncommitted Phase 7 cloud source/evidence is a separate staging decision; preserve its failed results and do not silently mix it into the static publish artifact.
