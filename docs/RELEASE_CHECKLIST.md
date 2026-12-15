# QueueLess portfolio release checklist

Status is based on local verification as of 2026-12-15. Six screenshots are
approved for a future commit. No commit, binary upload or public repository
change is authorized yet.

## Evidence prepared

- [x] Source research reports distinguish validation, ID and OOD synthetic
  results and negative hybrid findings.
- [x] Frozen Phase 3D protocol, dataset identity and eight serving-file hashes
  have tracked receipts and local integrity checks.
- [x] Local synthetic-only Compose profile, explicit seed commands and guarded
  prediction behavior are documented.
- [x] Six selected actual screenshots have optimized local copies, reviewed for
  credentials, personal data and misleading live-data claims. Final visual,
  metadata and SHA-256 checks passed; 32 README local links resolve.
- [x] README, diagrams, API guide, model card and release notes draft prepared.
- [x] Local no-cache Linux hash-lock build, isolated artifact-free and trusted
  backend checks, 41 frontend unit tests and 13 Chromium workflow executions
  passed; measured details are in PHASE6D_REPORT and PHASE6D_EVIDENCE.
- [x] Tracked current files and 16 available commits scanned for high-confidence
  credential patterns and sensitive generated filenames; no matches found.
- [x] Screenshot copies approved after visual and PNG-metadata privacy review;
  `.gitignore` exposes only the six selected files.
- [ ] Screenshots reviewed in the final diff and committed after authorization.
- [x] Owner confirmed source licensing rights and exact copyright line; MIT
  `LICENSE`, Python metadata and frontend metadata added. Direct package
  attribution inventory is documented. A local wheel contains the MIT license
  expression and file.
- [ ] Model-binary and research-dataset distribution rights and required
  notices reviewed separately before any GitHub Release asset upload.
- [ ] GitHub-hosted public CI executed and passed on a protected branch.
- [ ] Trusted runner/store provisioned and full hosted verification executed,
  or clearly retained as a local-only limitation.
- [x] Eight-file archive verified locally; archive and file identities recorded
  in `SERVING_BUNDLE_RELEASE_RECEIPT.json`. No binary was uploaded.
- [ ] Trusted artifact distribution channel and independent publisher receipt
  established. Hashes verify bytes but do not authenticate an unknown source.
- [x] Available Git history reviewed: 16 commits, one author and committer
  identity, with a personal email address; one earlier nonsecret Windows user
  path in `frontend/README.md`. The current README path is generic, and no
  history was rewritten.
- [ ] Owner accepts disclosure of historical Git identity/path before public
  push, or chooses to keep the repository private. Future commits can use a
  GitHub no-reply address without changing old commits.
- [ ] Final release candidate committed after reviewing `git status`, ignored
  files, Git diff and screenshot inventory.
- [ ] User authorizes any GitHub push or release publication.

## Public demo blockers

The current Compose profile is for local loopback use. Public hosting needs
TLS, per-user identity and audit, distributed rate limiting, SQLite backup
and retention, an artifact provenance channel, and real-world validation.
There is no live feed or future-state forecast. A campus pilot additionally
needs permission, privacy review and collection procedures. Do not expose the
shared local operator token publicly.

**Proposed trusted artifact route:** keep the versioned eight-file ZIP in an
owner-controlled private offline store or authenticated private object store,
publish a detached signed release receipt through an independently trusted
channel, and verify both its archive SHA-256 and every file against the tracked
serving manifest before deserialization. Provision only on protected local
machines/runners. Do not attach model joblib files to pull-request jobs or
publish the eight-file bundle before the separate rights and upload approvals.
Never attach the research dataset. This is a proposal, not an implemented
distribution service.

The archive is now prepared for a **possible future** GitHub Release asset,
subject to model-distribution rights, dependency notices, an independent
publisher receipt, and explicit upload approval. The tracked
`SERVING_BUNDLE_RELEASE_RECEIPT.json` records its exact byte identity. Do not
attach the research dataset or any operator credential.

## Final commit and publication sequence — instructions only

1. Review `git status --short --untracked-files=all`, `git diff --check`,
   `git diff --stat`, the six approved images and the pending `LICENSE`.
   Ensure no ignored model, dataset, database, archive or credential is staged.
2. After explicit commit approval, stage only the reviewed source and release
   files. Include exactly the six `docs/images/*.png` named in the README;
   review `git diff --cached --stat`, `git diff --cached --check` and
   `git diff --cached --name-only` before making the commit. Suggested message:
   `docs(release): license QueueLess and prepare portfolio release`.

   ```powershell
   git add -- .gitignore README.md CHANGELOG.md LICENSE pyproject.toml frontend/README.md frontend/package.json frontend/package-lock.json
   git add -- docs/ARCHITECTURE.md docs/PROJECT_PLAN.md docs/PROGRESS.md docs/ARCHITECTURE_DIAGRAMS.md docs/LICENSE_REVIEW.md docs/PHASE6D_REPORT.md docs/PHASE6D_EVIDENCE.json docs/RELEASE_CHECKLIST.md docs/SERVING_BUNDLE_RELEASE_RECEIPT.json
   git add -- docs/images/landing.png docs/images/dashboard.png docs/images/guarded-prediction.png docs/images/operator-analytics.png docs/images/research.png docs/images/mobile-dashboard.png
   git diff --cached --name-only
   git diff --cached --stat
   git diff --cached --check
   # Only after reviewing the staged changes and receiving commit approval:
   git commit -m "docs(release): license QueueLess and prepare portfolio release"
   ```
3. Before any public push, decide whether the existing Git author email and
   historical local path may remain public. Configure a GitHub no-reply email
   for *future* commits if desired; this does not rewrite the 16 existing
   commits. Protect `main`, restrict the trusted runner and confirm that the
   offline store is unavailable to pull-request jobs.
4. After separate push approval, create or select a GitHub repository and push
   the reviewed commit. Observe the public clean-checkout workflow results;
   do not add a passing badge until GitHub actually reports a pass. The manual
   trusted workflow requires a separately provisioned protected runner/store
   and must not accept untrusted pull-request model files.
5. After separate release and model-binary distribution approvals, create a
   release from a reviewed tag. Verify the local archive against the tracked
   receipt and manifest, then attach only the approved eight-file ZIP and an
   independently trusted publisher receipt. Never upload the research dataset,
   credentials, SQLite volume or local browser traces. A public cloud demo is
   a separate deployment decision.

## Suggested GitHub metadata and release copy

**Repository description:** `QueueLess — reproducible synthetic queue research and a transparent FastAPI/React demonstration.`

**Topics:** `queue-simulation`, `discrete-event-simulation`, `machine-learning`,
`fastapi`, `react`, `typescript`, `xgboost`, `data-science`, `reproducible-research`.

**Proposed initial release notes:** QueueLess combines QueueSim, a 97,238-row
synthetic research dataset, frozen mathematical/ML comparisons, and a
privacy-conscious local product demonstration. The preselected standalone
XGBoost reached 0.5089-minute ID and 0.5605-minute held-configuration OOD
restricted-Y15 MAE on scoreable synthetic arrivals. Residual hybrids did not
improve validation MAE. A service-probability guard withholds incompatible
outputs; uncertainty intervals still under-cover some nonempty queues. The
local Docker demo requires a separately trusted eight-file model bundle.
No real-world accuracy or hosted CI pass is claimed.

## Evidence-backed resume bullet proposals

- Built a versioned SimPy queue simulator and data pipeline producing 97,238
  validated synthetic observations across 700 independent runs and 35
  configurations, with run-isolated train/validation/ID/OOD splits.
- Implemented a frozen current-arrival evaluation protocol comparing queueing
  baselines, random forest, XGBoost and residual hybrids; preselected XGBoost
  achieved 0.5089-minute ID and 0.5605-minute held-configuration OOD Y15 MAE
  on eligible synthetic arrivals while reporting negative hybrid results.
- Developed a FastAPI/SQLite and React/TypeScript local demo with SHA-verified
  model loading, a consistency guard, synthetic provenance and protected
  aggregate analytics; verified 373 backend tests, 41 frontend unit tests and
  13 local Chromium workflow executions at the Phase 6C baseline.
