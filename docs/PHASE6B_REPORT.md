# Phase 6B — CI/CD and clean-checkout verification

Date: 2026-12-15 IST. Starting commit `31e48ea`; the working tree was clean
before Phase 6B edits. No commit, push, external deployment, model training,
recalibration, scientific serving-policy change or research artifact change.

## Implemented

- SHA-pinned, read-only GitHub Actions public CI for artifact-free backend
  checks, frontend checks and both Docker builds.
- Separate manual main-only trusted workflow with a fixed protected offline
  store and hash verification before staging any joblib model file.
- `frozen_artifacts` pytest marker on the eight tests requiring ignored frozen
  models. No tests were deleted or silently skipped. The 361-test Phase 6A
  baseline plus five Phase 6B tests yields 366 collected backend tests.
- Windows/Linux Playwright executable selection and OS-temp, disposable
  synthetic database. No operator credential enters screenshots or retained
  CI artifacts.
- LF checkout policy for text, plus exact-byte preservation for the frozen
  Phase 3D protocol JSON and deployment manifest.

## Actual local verification

| Check | Measured result |
| --- | --- |
| Clean tracked clone at `31e48ea` | Clean; ignored models and dataset absent |
| Final uncommitted source overlay | 13 changed/new source files copied into an LF clone, no ignored artifacts |
| Artifact-free backend suite | **358 passed, 8 deselected, 4 dependency warnings** in 120.23 s |
| Trusted input preflight | Eight model files and frozen protocol verified; dataset logical digest `7dfa8cb9631e33303ddaa34c771a9b02540038e6d8d087ed7bd90977d9232e27`; dataset not copied |
| Trusted full backend suite | **366 passed, 4 dependency warnings** in 111.87 s |
| Clean-snapshot frontend | Fresh offline-cache `npm ci`: 160 packages added, audit of 167 packages found zero vulnerabilities; typecheck, Biome lint/format, **41 unit tests** and build passed |
| Browser harness after change | **Six Chromium workflows passed** in 18.1 s on Windows |
| Clean-snapshot Docker builds | Both Linux images built without model/data build context; backend 727,142,423 bytes, frontend 102,517,776 bytes |
| Linux backend runtime | `pip check` and Phase 3D protocol hash passed inside image |
| Local Compose smoke | Readiness true; fictional demo probabilities withheld with correct reason, unchanged Y15 6.548007488250732 and separate interval point 4.867127418518066; stack stopped |
| Dependency and quality checks | npm dependency tree valid, registry audit zero vulnerabilities, Ruff lint/format and Git whitespace passed; hash locks unchanged |
| Workflow syntax | actionlint 1.7.12 passed locally after declaring the trusted runner label in `.github/actionlint.yaml` |
| Final quality recheck | Five focused CI security tests, Ruff lint, Ruff format (188 files), `pip check`, protocol/model checksums and Git whitespace passed |

The backend tests in the temporary checkout reused the existing Windows
virtual environment with `PYTHONPATH` pointing at the checkout. This verified
the checkout's source and absence of ignored artifacts; it was **not** a
fresh Windows hash-lock installation. The frontend did perform a fresh
`npm ci` using the lock and local npm cache. The Linux Docker dependency layer
was cached from the earlier verified hash-locked install; the rebuilt image's
runtime `pip check` passed. Neither GitHub-hosted nor self-hosted Actions has
been executed.

## Failures investigated

The first default Windows clean clone converted the frozen Phase 3D protocol
JSON to CRLF, changing its SHA-256; Biome likewise rejected CRLF frontend
files. `.gitattributes` now preserves LF text and exact frozen protocol bytes.
The first artifact-free run also exposed a synthetic API workflow test that
loads frozen models. It was correctly marked `frozen_artifacts`, increasing
the protected count from seven to eight; no assertion was weakened. One
temporary dataset rename returned Windows access denied in that first run;
the same focused test passed on rerun without a code change, and the final
artifact-free and full suites both passed. Failed attempts are not counted
as successful checks.
The final focused security-test invocation also hit a sandbox denial while
creating pytest temporary directories; the same five tests passed in an
unsandboxed rerun. No test or application code was changed for that rerun.

## Limitations and release boundaries

The public workflow has not run on GitHub; hosted Windows wheel availability,
Node setup and hosted Docker builds remain unmeasured. A protected
`queueless-trusted` Windows runner with read-only access to
`C:\QueueLessTrusted` is not provisioned, so the trusted workflow is prepared
but cannot yet be claimed as hosted verification. Linux Playwright selection
is implemented but Chromium execution on Linux has not been measured. The
final Phase 6B source overlay is uncommitted, so a *Git-clean checkout of that
final code* is not possible until a commit is authorized. No model binaries
or research datasets were uploaded. Public deployment remains out of scope.
