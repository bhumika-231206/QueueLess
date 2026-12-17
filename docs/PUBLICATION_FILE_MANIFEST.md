# Phase 8C2 publication file manifest

**Proposed only. No staging authorization or execution.** Inventory is relative to publication HEAD `d0d45fe77e497b964f1c8de91513b8569c90ff91` and the Phase 8C2 working tree. `M` means modified tracked file; `U` means untracked file. There are no deleted paths. `INCLUDE` identifies a suitable static-portfolio candidate subject to final owner review and clean-checkout verification. `EXCLUDE` means keep the local work intact but omit it from a static-portfolio commit. `OWNER REVIEW` means the file is mixed-scope, historical, or potentially misleading until the owner decides its publication scope.

## INCLUDE - static source, tests and release documentation

These files implement the read-only seven-example edition, its exact fixture, notices, manual Pages gate, verification or research disclosure. They contain no model binary or protected observation data. The Phase 8 reports preserve the original stage status as historical evidence.

```text
M README.md
M docs/PROGRESS.md
M frontend/README.md
M frontend/src/features/research/ResearchPage.tsx
M frontend/src/styles.css
M frontend/tests/e2e/customer.spec.ts
M frontend/vite.config.ts
M .github/workflows/ci.yml
U .github/workflows/portfolio-pages.yml
U docs/PHASE8A_EVIDENCE.json
U docs/PHASE8A_REPORT.md
U docs/PHASE8B1_EVIDENCE.json
U docs/PHASE8B1_REPORT.md
U docs/PHASE8B2_EVIDENCE.json
U docs/PHASE8B2_REPORT.md
U docs/PHASE8B3_EVIDENCE.json
U docs/PHASE8B3_REPORT.md
U docs/PHASE8C_EVIDENCE.json
U docs/PHASE8C_REPORT.md
U docs/PHASE8C1_EVIDENCE.json
U docs/PHASE8C1_REPORT.md
U docs/PHASE8C2_EVIDENCE.json
U docs/PHASE8C2_REPORT.md
U docs/PORTFOLIO_RELEASE_CHECKLIST.md
U docs/PORTFOLIO_THIRD_PARTY_NOTICES.md
U docs/PUBLICATION_FILE_MANIFEST.md
U frontend/playwright.portfolio.config.ts
U frontend/portfolio-fixture-identity.ts
U frontend/portfolio/index.html
U frontend/src/portfolio/PortfolioApp.tsx
U frontend/src/portfolio/ScenarioExplorer.tsx
U frontend/src/portfolio/data.ts
U frontend/src/portfolio/main.tsx
U frontend/tests/portfolio.acceptance.ts
U frontend/tests/portfolio.browser.ts
U frontend/tests/portfolio.test.tsx
U publication/portfolio_predictions_v1.json
U tests/unit/test_portfolio_fixtures.py
U tools/generate_portfolio_fixtures.py
```

## INCLUDE - negative cloud evidence and authorization context

The README links to the latest checkpoint. These files retain actual failed 0.1-vCPU evidence and the unresolved model-cloud-use decision; they are historical local experiments, not a cloud deployment claim. The checkpoint links to the other two files.

```text
U docs/CLOUD_MODEL_AUTHORIZATION_REVIEW.md
U docs/PHASE7C_CHECKPOINT.md
U docs/PHASE7C_EVIDENCE.json
```

## OWNER REVIEW - mixed changes or optional historical cloud material

The two frontend configuration files mix static and cloud test changes. Their static parts are required for a clean static build; staging the whole files while omitting cloud test files would leave broken script/config references. The backend application file currently matches the fixture generator's private source-hash receipt; omitting it would make public-source replay of that receipt impossible. Its change also affects API readiness and rate-limit behavior, so require a full backend regression before deciding to include it. The paired backend test belongs with that decision. The remaining modified frontend files and deployment guide belong to the deferred cloud/full-stack work. Earlier Phase 7 reports are preserved locally but need an owner decision on scope; `CLOUD_RESOURCE_VALIDATION.md` and `PHASE7C_REPORT.md` predate later measured runs and must be labeled historical if published.

```text
M docs/DEPLOYMENT.md
M frontend/package.json
M frontend/playwright.config.ts
M frontend/src/features/customer/format.ts
M frontend/src/features/operator/OperatorPage.tsx
M frontend/tsconfig.json
M src/queueless/api/app.py
M tests/unit/test_api_foundation.py
U docs/CLOUD_RESOURCE_VALIDATION.md
U docs/PHASE7B_EVIDENCE.json
U docs/PHASE7B_REPORT.md
U docs/PHASE7C_C6B1_VERIFICATION.json
U docs/PHASE7C_REPORT.md
U docs/RENDER_DEMO.md
```

## EXCLUDE - dormant cloud deployment and benchmark implementation

These are local Phase 7 experiments and container entry points for deferred full-stack cloud hosting. The failed benchmark evidence remains in the included checkpoint/evidence. Exclusion here means **do not stage**, never delete or alter these files. The source and tests can be reviewed for a later separate release.

```text
U deploy/render-entrypoint.sh
U deploy/render.Dockerfile
U frontend/playwright.cloud.config.ts
U frontend/tests/cloud.test.tsx
U frontend/tests/e2e/cloud.container.ts
U render.yaml
U src/queueless/cloud/__init__.py
U src/queueless/cloud/app.py
U src/queueless/cloud/bootstrap.py
U src/queueless/cloud/limits.py
U tests/unit/test_benchmark_cloud_harness.py
U tests/unit/test_cloud.py
U tools/benchmark_cloud.py
U tools/benchmark_cloud_sustained.py
U tools/diagnose_cloud_cpu.py
```

## Six newer screenshots - proposal, still ignored

The actual static captures were visually checked against the six already tracked full-stack screenshots. They have no visible credentials or private paths, use explicit fictional/synthetic labels, and do not claim live inference. They remain under ignored `artifacts/portfolio/screenshots/`; **none is in the status inventory or proposed staging commands**. If the owner approves publication, copy only these exact files to narrowly allowlisted paths:

| Ignored source basename | Proposed trackable path | README placement |
| --- | --- | --- |
| `landing.png` | `docs/images/portfolio-landing.png` | Static edition introduction |
| `scenario-explorer.png` | `docs/images/portfolio-scenarios.png` | Static explorer section |
| `probabilities-available.png` | `docs/images/portfolio-probabilities-available.png` | Paired guard explanation, captioned as a crop |
| `probabilities-withheld.png` | `docs/images/portfolio-probabilities-withheld.png` | Beside available example, captioned as a crop |
| `research.png` | `docs/images/portfolio-research.png` | Research transparency section |
| `mobile.png` | `docs/images/portfolio-mobile.png` | Responsive static experience |

Keep `docs/images/landing.png`, `dashboard.png`, `guarded-prediction.png`, `operator-analytics.png`, `research.png`, and `mobile-dashboard.png` in the README's **full-stack local demo** section. Do not change `.gitignore` or copy the new captures before the owner's decision.

## Selective staging procedure for a later authorized phase

The following commands are **instructions only and were not run**. Execute only after the owner resolves the mixed-file and trusted-runner decisions. Never use `git add .` or `git add -A`. The include list above gives the exact paths; use these explicit groups, then inspect the staged diff and run a clean-checkout build.

```powershell
git add -- README.md docs/PROGRESS.md frontend/README.md frontend/src/features/research/ResearchPage.tsx frontend/src/styles.css frontend/tests/e2e/customer.spec.ts frontend/vite.config.ts
git add -- .github/workflows/ci.yml .github/workflows/portfolio-pages.yml publication/portfolio_predictions_v1.json docs/PORTFOLIO_THIRD_PARTY_NOTICES.md docs/PORTFOLIO_RELEASE_CHECKLIST.md docs/PUBLICATION_FILE_MANIFEST.md
git add -- docs/PHASE8A_EVIDENCE.json docs/PHASE8A_REPORT.md docs/PHASE8B1_EVIDENCE.json docs/PHASE8B1_REPORT.md docs/PHASE8B2_EVIDENCE.json docs/PHASE8B2_REPORT.md docs/PHASE8B3_EVIDENCE.json docs/PHASE8B3_REPORT.md
git add -- docs/PHASE8C_EVIDENCE.json docs/PHASE8C_REPORT.md docs/PHASE8C1_EVIDENCE.json docs/PHASE8C1_REPORT.md docs/PHASE8C2_EVIDENCE.json docs/PHASE8C2_REPORT.md
git add -- docs/CLOUD_MODEL_AUTHORIZATION_REVIEW.md docs/PHASE7C_CHECKPOINT.md docs/PHASE7C_EVIDENCE.json
git add -- frontend/playwright.portfolio.config.ts frontend/portfolio-fixture-identity.ts frontend/portfolio/index.html frontend/src/portfolio/PortfolioApp.tsx frontend/src/portfolio/ScenarioExplorer.tsx frontend/src/portfolio/data.ts frontend/src/portfolio/main.tsx frontend/tests/portfolio.acceptance.ts frontend/tests/portfolio.browser.ts frontend/tests/portfolio.test.tsx tests/unit/test_portfolio_fixtures.py tools/generate_portfolio_fixtures.py
# Resolve mixed hunks first; stage only the approved static changes:
git add -p -- frontend/package.json frontend/tsconfig.json
# Decide whether the fixture source-hash receipt requires these backend changes:
git add -p -- src/queueless/api/app.py tests/unit/test_api_foundation.py
git diff --cached --name-only
git diff --cached --stat
git diff --cached --check
```

Do not run these commands until approval. A committed checkout cannot build the portfolio until the static hunks in `frontend/package.json` and `frontend/tsconfig.json` are staged correctly. The existing executable `.github/workflows/trusted-verification.yml` is **already tracked**, not in the changed-file inventory; remove or archive it as non-executable in a separately approved change before making the repository public.

## Phase 8C3 actual selective index (supersedes proposed classifications)

Base HEAD: `d0d45fe77e497b964f1c8de91513b8569c90ff91`. The owner authorized only staging and local verification. The 8C2 section above remains a historical decision record. The index has 57 changed path records including one byte-preserving workflow rename. No commit or publication occurred.

### Staged INCLUDE paths, exact Git name-status

```text
M	.github/workflows/ci.yml
A	.github/workflows/portfolio-pages.yml
M	README.md
M	docs/CI_CD.md
A	docs/CLOUD_MODEL_AUTHORIZATION_REVIEW.md
A	docs/PHASE7C_CHECKPOINT.md
A	docs/PHASE7C_EVIDENCE.json
A	docs/PHASE8A_EVIDENCE.json
A	docs/PHASE8A_REPORT.md
A	docs/PHASE8B1_EVIDENCE.json
A	docs/PHASE8B1_REPORT.md
A	docs/PHASE8B2_EVIDENCE.json
A	docs/PHASE8B2_REPORT.md
A	docs/PHASE8B3_EVIDENCE.json
A	docs/PHASE8B3_REPORT.md
A	docs/PHASE8C1_EVIDENCE.json
A	docs/PHASE8C1_REPORT.md
A	docs/PHASE8C2_EVIDENCE.json
A	docs/PHASE8C2_REPORT.md
A	docs/PHASE8C3_EVIDENCE.json
A	docs/PHASE8C3_REPORT.md
A	docs/PHASE8C_EVIDENCE.json
A	docs/PHASE8C_REPORT.md
A	docs/PORTFOLIO_RELEASE_CHECKLIST.md
A	docs/PORTFOLIO_THIRD_PARTY_NOTICES.md
M	docs/PROGRESS.md
A	docs/PUBLICATION_FILE_MANIFEST.md
A	docs/images/portfolio-landing.png
A	docs/images/portfolio-mobile.png
A	docs/images/portfolio-probabilities-available.png
A	docs/images/portfolio-probabilities-withheld.png
A	docs/images/portfolio-research.png
A	docs/images/portfolio-scenarios.png
R100	.github/workflows/trusted-verification.yml	docs/workflows/trusted-verification.yml.txt
M	frontend/README.md
M	frontend/package.json
A	frontend/playwright.portfolio.config.ts
A	frontend/portfolio-fixture-identity.ts
A	frontend/portfolio/index.html
M	frontend/src/features/research/ResearchPage.tsx
A	frontend/src/portfolio/PortfolioApp.tsx
A	frontend/src/portfolio/ScenarioExplorer.tsx
A	frontend/src/portfolio/data.ts
A	frontend/src/portfolio/main.tsx
M	frontend/src/styles.css
M	frontend/tests/e2e/customer.spec.ts
A	frontend/tests/portfolio.acceptance.ts
A	frontend/tests/portfolio.browser.ts
A	frontend/tests/portfolio.test.tsx
M	frontend/tsconfig.json
M	frontend/vite.config.ts
A	publication/portfolio_predictions_v1.json
M	src/queueless/api/app.py
M	tests/unit/test_api_foundation.py
M	tests/unit/test_ci_workflows.py
A	tests/unit/test_portfolio_fixtures.py
A	tools/generate_portfolio_fixtures.py
```

The rename moves the trusted workflow from executable ``.github/workflows/trusted-verification.yml`` to non-executable ``docs/workflows/trusted-verification.yml.txt``. The staged frontend package and tsconfig blobs omit cloud-only entries. Staged Phase 7C failure evidence has trailing spaces removed on 12 blank lines (24 bytes), with identical parsed JSON measurements.

### Remaining unstaged tracked paths (6); EXCLUDE

```text
docs/DEPLOYMENT.md
frontend/package.json
frontend/playwright.config.ts
frontend/src/features/customer/format.ts
frontend/src/features/operator/OperatorPage.tsx
frontend/tsconfig.json
```

### Remaining untracked paths (21); EXCLUDE

```text
deploy/render-entrypoint.sh
deploy/render.Dockerfile
docs/CLOUD_RESOURCE_VALIDATION.md
docs/PHASE7B_EVIDENCE.json
docs/PHASE7B_REPORT.md
docs/PHASE7C_C6B1_VERIFICATION.json
docs/PHASE7C_REPORT.md
docs/RENDER_DEMO.md
frontend/playwright.cloud.config.ts
frontend/tests/cloud.test.tsx
frontend/tests/e2e/cloud.container.ts
render.yaml
src/queueless/cloud/__init__.py
src/queueless/cloud/app.py
src/queueless/cloud/bootstrap.py
src/queueless/cloud/limits.py
tests/unit/test_benchmark_cloud_harness.py
tests/unit/test_cloud.py
tools/benchmark_cloud.py
tools/benchmark_cloud_sustained.py
tools/diagnose_cloud_cpu.py
```

All untracked paths above remain outside the publication index; some are deferred Phase 7 cloud source and historical reports. Ignored model binaries, datasets, local build outputs and screenshot originals are not enumerated by Git and remain excluded. The six approved documentation screenshots are individually force-staged. No ``git add .`` or ``git add -A`` was used.
