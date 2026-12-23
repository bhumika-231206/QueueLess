# Phase 6B CI and clean-checkout protocol

## Hosted verification update — 24 December 2026

The public artifact-free workflow successfully completed on GitHub at commit `c0704c0e12b693f6fee8b0533ea403058b9d44df`: [clean-checkout CI run #2](https://github.com/bhumika-231206/QueueLess/actions/runs/50117489666).

All three jobs reported success: Windows backend dependency integrity, lint/format and artifact-free tests; frontend typecheck, lint/format, unit tests, dependency checks and production build; and artifact-free Docker builds. This run did not validate private frozen artifacts, a live deployment or real-world predictive accuracy. The statements below about unexecuted hosted workflows describe earlier candidate snapshots, not the verified public commit.

## Phase 8C3 publication safety update

The historical trusted self-hosted workflow is archived byte-for-byte at
[`docs/workflows/trusted-verification.yml.txt`](workflows/trusted-verification.yml.txt).
It is no longer executable from `.github/workflows/`. This prevents a public
repository from dispatching unreviewed main-branch code on a runner that can
access private model artifacts or research datasets. The Phase 6B description
below records how that workflow operated when it was active; it is not a
current hosted verification option. Public CI remains artifact-free and runs
on GitHub-hosted runners. Full frozen-artifact tests require a separate trusted
local environment with SHA-256-verified private inputs. Do not upload those
inputs to public CI or re-enable a self-hosted workflow without a new security
review and owner authorization.

The Phase 8C3 staged-index snapshot collected **380 backend tests**: **369
artifact-free passed with 11 frozen-artifact tests deselected**, and **380
passed** after hash-verified local serving files and the ignored fixture receipt
were provisioned. The counts in the historical Phase 6B inventory below refer
to that earlier stage. The archived workflow is not an executable or hosted
verification path. Five portfolio Chromium workflows passed in the staged
snapshot; six full-stack Chromium workflows passed in the ordinary local
worktree. No GitHub-hosted job has been run for this candidate.

## Test inventory and scopes

The 361-test Phase 6A backend baseline is preserved. Phase 6B adds three
trusted-input and two workflow-security tests, yielding 366 collected backend tests. The eight
tests marked `frozen_artifacts` are the four frozen-model inference tests and
one metadata/tampering test in `test_api_inference.py`, the complete synthetic
API workflow in `test_api_analytics.py`, and two frozen demo/output tests in
`test_consistency_guard.py`. Run `pytest -m 'not frozen_artifacts'` for
**358 artifact-free backend tests**; run unfiltered `pytest` only after trusted
model provisioning. The marker excludes exactly eight tests. It does not turn
missing inputs into skips: an unmarked test that
needs an ignored artifact fails the public job and must be classified.

| Scope | Count | Inputs beyond tracked source and pinned dependencies |
| --- | ---: | --- |
| Backend artifact-free | 358 | Tracked configs, evidence, notebooks and temporary fixtures; no ignored models or research dataset |
| Backend frozen-model dependent | 8 | Eight SHA-256-pinned files in `configs/deployment/serving_artifacts_v1.json` |
| Backend research-dataset dependent | 0 | No current pytest test reads the ignored research bundle; trusted preflight hashes it |
| Chromium browser dependent | 6 | Frozen models, disposable synthetic SQLite, test-only token, Chromium and frontend dependencies |
| Container dependent pytest tests | 0 | Two Docker image builds and a local Compose smoke check are separate checks |

The eight model files are three frozen joblib binaries and their five pinned
JSON metadata/receipt files. The research bundle lives at
`data/synthetic/queueless-research-v1`; the trusted preflight checks its
manifest, manifest SHA, five file hashes and logical digest against
`docs/RESEARCH_DATASET_EVIDENCE.json`, without loading ID/OOD outcomes.
No model binary or research dataset is committed or uploaded.

Required model paths under `artifacts/ml/` are
`phase3b_v1_verified/models/{xgboost.joblib,xgboost.json}`,
`phase3c_stage3_v1/{interval.joblib,protocol.json,results.json}`, and
`phase3c_stage4_v1/{survival.joblib,protocol.json,results.json}`. Their exact
SHA-256 values are in the tracked serving manifest. The trusted store also
needs `data/synthetic/queueless-research-v1` with its manifest and five
manifest-listed data files for identity verification only.

## Workflow boundaries

`.github/workflows/ci.yml` runs on main pushes, pull requests and manual
dispatch. It has three jobs: Windows/Python 3.12 hash-locked Ruff, `pip check`
and artifact-free pytest; Ubuntu/Node 26 npm-lock typecheck, lint, format,
unit, dependency audit and production build; and Ubuntu Docker builds of the
Linux-hash-locked backend and npm-locked frontend. Image builds need no model
mount and do not claim runtime readiness. Cache keys derive from the Windows
Python or npm lock; pip still verifies SHA-256 requirements and `npm ci`
verifies package integrity. Neither Docker build nor CI caches contain research
artifacts. Workflow permissions are `contents: read`, checkout does not
persist credentials, actions are pinned to full commit SHA, and no PR step
receives operator tokens or trusted model files. There is no
`pull_request_target`, binary upload, image push or deployment.

`.github/workflows/trusted-verification.yml` is manual and restricted to the
main branch on a separately provisioned Windows x64 runner labeled
`queueless-trusted`. The offline, access-controlled input store must be at
`C:\QueueLessTrusted`, outside the checkout. `tools/prepare_trusted_ci.py`
fails if that store, a pinned model file, the Phase 3D protocol or the frozen
dataset identity is missing/mismatched; only then does it stage the eight
model files into the checkout. The dataset is never copied. The workflow runs
unfiltered backend pytest and all six Chromium workflows with a disposable
synthetic database and process-generated operator token. Browser screenshots
and test output stay local to the runner; no upload action is configured.
Protect main and the trusted runner before enabling this workflow. A shared
token is still not per-user production authentication.

Pinned action sources: [checkout v6.0.3](https://github.com/actions/checkout/commit/df4cb1c069e1874edd31b4311f1884172cec0e10),
[setup-python v6.1.0](https://github.com/actions/setup-python/commit/83679a892e2d95755f2dac6acb0bfd1e9ac5d548),
[setup-node v6.3.0](https://github.com/actions/setup-node/commit/53b83947a5a98c8d113130e565377fae1a50d02f).
The self-hosted runner must support these actions' runtime requirements.
The custom runner label is declared in `.github/actionlint.yaml`; the public
and trusted workflows passed local actionlint 1.7.12 validation. This is a
static check, not a hosted workflow execution.

## Local commands and portability

From the root on Windows, use the existing virtual environment:

```powershell
& .\.venv\Scripts\python.exe -m pytest -q -m 'not frozen_artifacts'
& .\.venv\Scripts\python.exe tools\prepare_trusted_ci.py --trusted-root C:\QueueLessTrusted
& .\.venv\Scripts\python.exe -m pytest -q
```

The preparation command is for a **fresh checkout without** `artifacts/ml`.
For local verification, an already approved offline source workspace can
serve as the trusted root. Never point it at an untrusted PR artifact. Python
tests use controlled fixture models where possible; they do not modify frozen
research artifacts. Playwright selects `.venv/Scripts/python.exe` on Windows
and `.venv/bin/python` on Linux. Its server creates and removes a temporary
synthetic SQLite file in the OS temp directory, while the operator token is
generated in memory. Run `npm.cmd run test:e2e` on Windows or `npm run
test:e2e` on Linux after provisioning the verified models and Chromium.

The Windows wheel lock is not portable to Linux. The Linux lock currently
covers the runtime container, not the full scientific test environment;
therefore the public backend pytest job uses Windows. Docker builds validate
the Linux runtime dependency set. Cross-platform browser execution is coded
for both operating systems, but Linux Chromium execution must be measured
before claiming browser parity. Hosted GitHub Actions had not been run at the Phase 6B checkpoint; see the later hosted verification update above.
