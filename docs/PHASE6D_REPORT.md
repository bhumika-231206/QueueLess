# Phase 6D — local portfolio release preparation

**Status:** locally verified release candidate; the approved MIT source license
and six documentation images are prepared. No commit, GitHub push, hosted CI
run, public deployment or binary upload. Starting HEAD
was `038285416fcaaf23e1ce31aced8f5dd5eeba5549`, with a clean worktree.
Machine-readable measurements are in [PHASE6D_EVIDENCE.json](PHASE6D_EVIDENCE.json).

## Prepared release materials

The root README now presents the product, implemented system, verified
synthetic research, negative hybrid findings, consistency guard, Docker
prerequisites, testing and limitations. Four implemented-system Mermaid
diagrams are in [ARCHITECTURE_DIAGRAMS.md](ARCHITECTURE_DIAGRAMS.md).
The [release checklist](RELEASE_CHECKLIST.md) contains suggested GitHub
metadata, draft release notes, three evidence-backed resume bullets and
pending decisions. [CHANGELOG.md](../CHANGELOG.md) summarizes the local
candidate; [LICENSE_REVIEW.md](LICENSE_REVIEW.md) inventories direct package
licenses and compares source-license options. No license was selected.

Six actual application captures were visually reviewed and losslessly copied
to `docs/images/`. They show the fictional demo, guarded probability
state, synthetic operator analytics and responsive UI. No visible credential,
private local path, personal observation or live-data claim was found. The
original ignored browser screenshots were preserved. The six files were later
approved for future publication and narrowly unignored. **The README image
links will be broken on GitHub until these files are committed.**

| Release candidate image | Bytes | Original bytes |
| --- | ---: | ---: |
| `landing.png` | 311,624 | 344,293 |
| `dashboard.png` | 218,417 | 259,495 |
| `guarded-prediction.png` | 326,278 | 375,904 |
| `operator-analytics.png` | 369,706 | 418,919 |
| `research.png` | 671,511 | 716,965 |
| `mobile-dashboard.png` | 178,325 | 183,817 |
| **Total** | **2,075,861** | **2,299,393** |

## Reproducibility and regression

A no-cache Linux x86-64 backend Docker build completed using the tracked
Python 3.12 Linux hash lock with `--require-hashes` and binary wheels. Builder
and runtime `pip check` passed. This verifies the local Docker build, not a
GitHub-hosted runner or universal cross-platform reproducibility.

An isolated local Git clone at the starting commit was overlaid with Phase 6D
release-candidate changes. Before provisioning it contained no ignored model
files or research dataset. With the existing Windows `.venv` and `PYTHONPATH`
pointing into the clone, artifact-free backend pytest passed **365**, deselected
**8** frozen-model tests, and emitted **5** dependency/test warnings in
121.72 s. This is an isolated source check, not a fresh Windows dependency
installation. Offline `npm ci` added 160 packages and audited 167. Frontend
typecheck, lint, Biome format, 41 unit tests and production build passed in
that clone; unit tests took 16.12 s. Initial JS was 439.81 kB (133.33 kB
gzip), with a deferred chart chunk of 436.04 kB (123.25 kB gzip). These are
build output sizes, not first-visit transfer measurements.

Only after artifact-free checks, the trusted 130,658-byte eight-file archive
was hash-verified and provisioned into the clone. Its full backend suite
passed **373 tests**, with **5 warnings**, in 116.74 s. Warnings were a
Starlette/httpx deprecation, a deliberately duplicated ZIP-entry test
warning, and three scikit-learn logistic `C` deprecations. No test was
weakened or silently skipped. Original local Chromium passed **6** workflows;
the loopback public Compose profile passed **5**; the separate local operator
Compose profile passed **2**: **13 workflow executions** total. The original
browser run initially failed to spawn under the filesystem sandbox; it passed
when rerun with the approved local browser/process permissions. Both Compose
profiles were stopped without deleting their SQLite volumes.

The public-local container returned liveness `alive` and readiness `ready`,
exposed an explicitly synthetic snapshot, and returned HTTP 403 for analytics
and ingestion. The fixed demo's prediction returned probability status
`withheld`, reason `standalone_point_incompatible`; frozen point and interval
models were not adjusted. Protocol SHA-256, all eight model-file hashes and
research_v1 logical digest matched their tracked identities. The protected
ID/OOD outcomes were not opened. Ruff lint and format, `pip check`, full
`npm audit` (zero vulnerabilities), dependency-tree and Git whitespace checks
passed. `git diff --check` emitted only a Windows CRLF conversion notice for
`.gitignore`.

## Repository and security review

Before Phase 6D changes, 292 tracked files totaled 3,932,334 working-tree
bytes (about 3.75 MiB), across 16 available commits. Six tracked files were
at least 100 kB; none exceeded 1 MiB. The largest were a research SVG figure
(640,759 B), EDA evidence JSON (430,276 B), Phase 3D evidence JSON (316,088
B), Phase 3B evidence JSON (242,568 B), dataset configuration JSON (134,372
B), and a research PNG (132,525 B). These are metadata/figures, not model
weights or research data records.

The current tracked tree and available commit history were checked by path
and high-confidence token/key patterns. No private key, credential-pattern
match, tracked `.env` secret, SQLite file, joblib, archive or Parquet dataset
was found. `.env.example` files contain placeholders. An earlier frontend
README commit contained a nonsecret user-specific Windows path; the current
text now uses a relative path. One Git author email is not a GitHub no-reply
address. The owner should review identity metadata before a public push.
This audit is pattern-based and cannot prove that every secret or personal
detail was absent. No values from potential secrets were printed. No Git
history was rewritten.

The trusted verification workflow is manually triggered on `main`, uses a
restricted self-hosted Windows runner, read-only repository permission and a
protected offline store, and verifies frozen inputs before deserialization.
It has **not run on GitHub**; the runner/store and branch restrictions are
deployment prerequisites. Pull-request workflows do not receive credentials
or deserialize arbitrary contributed joblib files. Cached dependencies and
third-party container/base-image notices still need review before a public
binary distribution.

## Release decisions and blockers

MIT was selected for original QueueLess source after the owner confirmed
licensing rights and the exact copyright line. A standard `LICENSE` and
package metadata were added in the final preparation follow-up. Model files,
the synthetic dataset and screenshots remain separate rights decisions; the
six screenshots were approved for repository display. See
[LICENSE_REVIEW.md](LICENSE_REVIEW.md).

The six selected images are untracked and un-staged; include them in the
approved final commit before the README is released. The trusted model bundle needs an authenticated
distribution route and independent receipt; a matching SHA-256 alone does not
prove a download's origin. Hosted CI is unverified. The loopback demo is not a
public production service: TLS, per-user identity/audit, distributed rate
limits, backup and retention, public artifact provenance, and real-world
validation remain outstanding. No live feed, unrestricted wait, future queue
forecast or real-world accuracy claim is supported.

## Final release preparation follow-up

The owner confirmed the source-code rights and approved MIT with
`Copyright (c) 2026 Bhumika Gupta`. The standard license text, Python and
frontend package declarations, and attribution scope are now prepared.
Each of the six PNGs was reviewed again visually and for embedded metadata:
none had PNG text metadata, visible credentials, personal observations or a
private path. The ignore rule now exposes only those six filenames; they have
not been staged. The README's local Markdown links and image paths resolve.

The local, ignored eight-file serving ZIP was verified again: 130,658 bytes,
SHA-256 `9bf6f07cf0ab74c4a1c48d5cc6ebaeec043d6744dc7197f8e2083d8fdec7313b`.
Its eight file hashes matched the tracked manifest, the Phase 3D protocol hash
matched, and the research_v1 logical digest remained
`7dfa8cb9631e33303ddaa34c771a9b02540038e6d8d087ed7bd90977d9232e27`.
The new [release receipt](SERVING_BUNDLE_RELEASE_RECEIPT.json) records all
file sizes and identities. It is a byte-integrity record, not proof of
publisher authenticity or model-distribution rights. Nothing was uploaded.

The available 16-commit history has one author and committer identity. Its
email is personal rather than a GitHub no-reply address; the owner should
decide whether to publish that metadata. An earlier commit retains a
nonsecret user-specific Windows path, although the current frontend README
uses a relative path. No history rewrite was authorized or performed.
The public workflow grants read-only repository permission and supplies no
trusted artifacts to pull requests. The manual trusted workflow requires
`main` and a labeled self-hosted runner, verifies the offline store before
model deserialization, and uploads no binaries. Protected branch review,
runner isolation and store provisioning must precede hosted execution.

Release-metadata verification also passed: a local wheel contains the MIT
license expression and LICENSE file; full backend pytest passed 373 with five
warnings, frontend unit tests passed 41, frontend typecheck/lint/format/build
passed, and the six local Chromium workflows passed again. The seven Compose
browser workflows were verified immediately before this follow-up; no
application source changed. The latest backend rerun took 2023.92 s, unusually
long for this host and not a benchmark. The first attempts under the filesystem
sandbox failed at pytest temporary-file creation (299 passed, 74 setup errors)
and Vitest worker spawning (no tests collected). The first local wheel build
was also denied access to pip's temporary directory. Reruns with approved local
permissions passed. `npm audit` found zero vulnerabilities. GitHub-hosted
verification remains unobserved.
