# QueueLess progress

## 2026-12-13 — Phase 0

### Verified starting state

- Existing Windows workspace with initialized Git repository, branch `master`,
  no commits, and an untracked `.gitignore` containing `.venv/`.
- Existing isolated `.venv` uses Python 3.12.10 (64-bit); system site packages off.
- Initial installed distribution: pip 25.0.1. Initial `pip check` passed.
- Git 2.51.2.windows.1. No pre-existing application files or AGENTS.md found.
- User approved Phase 0 implementation and minimal dependency installation.

### Implementation

- Created the README, agent instructions, packaging/tool configuration, project
  plan, architecture documentation, minimal package, and editable-install smoke test.
- Preserved and extended `.gitignore` for caches, local secrets, data, and artifacts.
- Documented privacy, random seeds, independent research modules, future uncertainty
  and freshness support, and a future campus cafeteria pilot.
- Installed the project in editable mode in the original `.venv`, together with
  pytest, Ruff, and their required dependencies. Phase 0 is complete.

### Actual installed versions

Inventory from `& .\.venv\Scripts\python.exe -m pip list --format=json`:

| Distribution | Version | Role |
| --- | --- | --- |
| queueless | 0.1.0 | Local editable package |
| pytest | 9.2.0 | Test runner |
| ruff | 0.17.7 | Linter and formatter |
| colorama | 0.4.6 | pytest dependency on Windows |
| iniconfig | 2.3.1 | pytest dependency |
| packaging | 26.4 | pytest dependency |
| pluggy | 1.7.0 | pytest dependency |
| Pygments | 2.21.0 | pytest dependency |
| pip | 25.0.1 | Pre-existing installer, unchanged |

The isolated build used setuptools 80.10.2, confirmed by the installed package's
WHEEL metadata (`Generator: setuptools (80.10.2)`). Setuptools is a build dependency,
not a persistent runtime distribution in `.venv`. Python remains 3.12.10.

### Verification outcomes

Commands ran from the workspace root using the existing environment:

| Command | Actual outcome |
| --- | --- |
| `& .\.venv\Scripts\python.exe -m pip install -e ".[dev]"` | Successful editable installation on approved retry |
| `& .\.venv\Scripts\python.exe -m pip check` | No broken requirements found |
| `& .\.venv\Scripts\python.exe -m pytest` | Final run: 1 passed in 0.02s; no warnings |
| `& .\.venv\Scripts\python.exe -m ruff check .` | Final run: All checks passed |
| `& .\.venv\Scripts\python.exe -m ruff format --check .` | Final run: exit 0; 7 files already formatted |
| `git check-ignore -v .venv/Scripts/python.exe` | Ignored by .gitignore line 1 |
| `git status --short --untracked-files=all` | Nine intended project files untracked; nothing staged |
| `git diff --check` | Exit 0; no tracked diff because repository has no commits/tracked files |

Additional ignore checks confirmed pytest/Ruff caches and generated egg-info are
ignored. File review checked phase boundaries, module independence, documentation
links, and consistency of configuration and setup commands. The smoke test verifies
editable import location and installed metadata only, not ML or API behavior.

### Encountered issues and resolutions

- The first pip installation failed with permission denied on a temporary build
  tracker. An approved retry outside the sandbox succeeded. Pip also reported
  temporary cleanup warnings under the user's external Temp directory; those
  external paths were not removed as part of this project task.
- The initial pytest run passed but emitted a cache permission warning. The initial
  Ruff format check exited 1 because it could not access the failed temporary
  pytest cache directory. An approved, path-checked removal of that generated
  workspace directory and rerun outside the sandbox produced clean passes.
- No project blocker remains. Sandbox cache restrictions may recur in future tool
  sessions; they are recorded separately from application test failures.

### Scope and next steps

No simulator, datasets, models, API, frontend, or experimental results exist.
No Node.js, Codespaces, paid APIs, commits, or pushes were used.
Future work requires Phase 1 approval. Before experiments, establish reproducible
dependency resolution; the Phase 0 version ranges are not a lockfile.

Recommended next task: approve Phase 1 data contracts and simulation design, then
introduce only the dependencies needed for those components. No experimental
performance, uncertainty calibration, or real-world validation has been measured.

## 2026-12-14 — Phase 1A: contracts and simulation design

### Starting state and scope

- Read AGENTS.md, README.md, and all existing documentation before planning.
- Starting repository was clean on `main`, at `c7f3c2d` (Phase 0 foundation).
- User approved Phase 1A plus abandonment, forecast horizons, busy-counter semantics,
  schema versioning, and deterministic SHA-256 configuration fingerprints.
- The Phase 0 entry above is preserved as historical evidence, including its
  original branch/status and sandbox issues; it is not the current task status.

### Implemented

- Frozen keyword-only dataclasses and explicit validation for locations, counters,
  service specifications, arrival/availability schedules, scenarios, observations,
  seed streams, execution metadata, and dataset provenance.
- Schema 1.0.0 with UTC timestamps, derived minute durations, optional real-world
  measurements, operational/busy count validation, and unknown values retained.
- Separate completed service waits, confirmed censoring, abandonment, and missing
  outcomes. Abandonment time is never a completed waiting-time target.
- Collection validation for duplicates, references, source/schema consistency,
  capacity, run/closing horizons, configuration fingerprints, seed/replication reuse,
  and provenance timing. No silent repair or dataset generation.
- Explicit current-arrival feature allowlist with origin checking. Earlier
  15/30/60-minute forecasts cannot use this extractor's actual future state.
- Versioned canonical JSON/SHA-256 fingerprints, tested across Python hash seeds,
  equivalent integer/float configuration values, and meaningful setting changes.
- DATA_DICTIONARY and SIMULATION_DESIGN document field roles, version compatibility,
  privacy, future sampling/event ordering, warm-up, closing, patience extensions,
  independent replications, and limits of synthetic evidence.
- Updated README, AGENTS, architecture, project plan, and package description.

### Actual verification outcomes

All Python commands used the existing `.venv/Scripts/python.exe` from the repository
root. No dependency installation or virtual-environment recreation was performed.

| Command/check | Actual outcome |
| --- | --- |
| `& .\.venv\Scripts\python.exe -m pytest -p no:cacheprovider` | Initial implementation: 138 passed in 0.78s |
| `& .\.venv\Scripts\python.exe -m pytest` | Expanded suite: 142 passed in 0.75s, with one sandbox cache-permission warning |
| Same pytest command, approved outside-sandbox retry | Final suite: 142 passed in 0.59s, no warnings |
| `& .\.venv\Scripts\python.exe -m ruff check .` | All checks passed |
| `& .\.venv\Scripts\python.exe -m ruff format --check .` | Exit 0; 22 files already formatted |
| `& .\.venv\Scripts\python.exe -m pip check` | No broken requirements found |
| `git diff --check` | No whitespace errors; Git emitted Windows LF-to-CRLF conversion notices |
| `git check-ignore -v .venv/Scripts/python.exe` | Still ignored by .gitignore line 1 |

The suite includes the original smoke test and 141 unit cases. Handwritten fixture
objects do not constitute generated datasets or experimental results. Test counts
are not a coverage percentage or evidence of predictive accuracy.

Installed inventory verified unchanged: Python 3.12.10; queueless 0.1.0 editable;
pytest 9.2.0; Ruff 0.17.7; colorama 0.4.6; iniconfig 2.3.1; packaging 26.4;
pluggy 1.7.0; Pygments 2.21.0; pip 25.0.1. Setuptools 80.10.2 remains the recorded
Phase 0 isolated build backend, not a newly installed runtime dependency.

### Review, limitations, and next phase

Reviewed contract/documentation consistency, module independence, preserved Phase 0
history, identifier/privacy semantics, forecast feature exclusions, event-boundary
assumptions, and deterministic configuration serialization. No project blocker remains.

- The regular sandbox pytest run could not write its existing cache. The approved
  rerun resolved the warning; no product code was changed to mask it.
- Timezone labels are metadata, not checked against an IANA database. Timestamps
  themselves must be aware UTC. File parsers and migrations are not implemented.
- Validation cannot prove measurement availability, detect all PII in supplied text,
  reconstruct queue dynamics, verify seed derivation, or establish statistical
  independence. These limitations are documented explicitly.
- Fingerprint canonicalization is QueueLess format v1, not a cross-language JSON
  canonicalization standard. Dependency locking remains required before experiments.
- No simulator, patience simulation, dataset generation, ML, forecasting model, API,
  frontend, Node.js, Codespaces, paid API, real-data collection, commit, or push occurred.

Phase 1A is complete. Ready to plan Phase 1B under separate authorization: choose
initial scenario parameters and sampling details, pin then-needed dependencies,
implement the engine, and validate FIFO, event ordering, warm-up, closing, and replay
before generating research datasets. Abandonment simulation remains separately scoped.

## 2026-12-14 — Phase 1B: QueueSim

### Scope and starting state

- Read instructions, documentation, domain models, and validation contracts before
  planning. Starting tree was clean on main at `771afa1` (Phase 1A).
- User approved QueueSim, Little's-law validation, performance/memory measurement,
  exact hashed dependencies, one-scenario CLI, and actual scientific reporting.
- Phase 0 and Phase 1A entries above remain unchanged as historical evidence.

### Implemented

- Modular SimPy engine with arrival/service sampling, one FIFO queue, named counters,
  scheduled non-preemptive withdrawal/recovery, explicit simultaneous-event ordering,
  recording, invariant guards, state-integral metrics, and result wrappers.
- Reused existing schema-1.0.0 observations/configuration/provenance. Every run builds
  and validates observations, including summary-only runs before releasing output.
- Seven configurable synthetic profiles, master/replication seed derivation, separate
  PCG64 arrival/service streams, deterministic run IDs, existing SHA-256 configuration
  fingerprints, and nondeterministic wall-clock metadata kept separate.
- CENSOR and bounded DRAIN policies; incomplete customers remain visible. Warm-up
  cohorts do not reset queue state. Metrics distinguish counts, known waits, censored
  waits, time windows, operational/configured utilization, and finite-window effects.
- `python -m queueless.simulation` CLI (through the existing venv interpreter).
- Exact Windows x86-64/Python 3.12 hash lock, a standard-library wheel-lock helper,
  installation procedures, and explicit unverified cross-platform limitations.
- Published validation protocol before running benchmarks, then recorded actual
  replication summaries, child seeds, uncertainty, warm-up sensitivity, performance,
  and distribution diagnostics in the validation documents/JSON evidence.

### Actual checks and results

| Check | Actual outcome |
| --- | --- |
| Initial non-statistical suite | 179 passed in 0.92s |
| Full `& .\.venv\Scripts\python.exe -m pytest -s` | 183 passed in 56.49s; no warnings |
| Original Phase 1A tests | All 142 retained and passing |
| Statistical checks | Four tests passed; 32 base + 32 doubled-warm-up runs, plus distribution checks |
| Ruff lint | All checks passed |
| Ruff format check | Exit 0; 47 files already formatted |
| `pip check` | No broken requirements found |
| Hash-locked install | Pinned packages satisfied; setuptools installed successfully |
| Hash check with `--ignore-installed --dry-run --require-hashes` | All 11 third-party wheel candidates verified |
| Editable install with `--no-deps --no-build-isolation` | Successful approved retry |
| Git whitespace check | Passed; Windows LF-to-CRLF informational notices |

M/M/1 measured means (analytical expectation): Wq 4.558643 minutes (4.5), Lq 0.913036
customers (0.9), utilization 0.602065 (0.6), throughput 12.015062/hour (12). All accuracy
and precision gates passed. Little's-law uncorrected mean residual was -0.000129758
customers; maximum boundary-corrected residual was 2.220446049e-16. All cohort waiting
times were known after drain. No seed reroll, reduced sample requirement, or widened
tolerance was used. Full details and actual child seeds are in SIMULATION_RESULTS.json.

Representative demo: 115 arrivals, 114 completed services, one still in service;
known-wait mean 0.805605 minutes. CLI execution took 0.130943 seconds. A separately
timed summary demo took 0.131451 seconds. Preliminary analytical replication took
0.629388 seconds, predicting approximately 40.28 seconds for 64 runs; actual statistical
checks took 55.17 seconds. Separate tracemalloc peaks were 186,379 bytes (demo) and
9,566,340 bytes (analytical run), not total resident memory. No resource blocker arose.

### Dependency inventory

Existing Python 3.12.10 venv preserved. New runtime distributions: numpy 2.5.5 and
simpy 4.1.2. Setuptools 80.10.2 is now persistently installed for locked editable
builds. Remaining inventory unchanged: queueless 0.1.0 editable, pytest 9.2.0,
ruff 0.17.7, colorama 0.4.6, iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0,
Pygments 2.21.0, pip 25.0.1. No SciPy, pandas, Node.js, or other package was added.

Restricted pip attempts could not access packages or temporary build files. Approved
outside-sandbox retries completed download and editable-build actions. Some restricted
pip commands emitted external Temp cleanup warnings; those unrelated external paths
were not removed. The full pytest run used approved outside-sandbox execution because
prior phases established cache-permission restrictions. Initial Ruff findings were
fixed before the final passing lint check; no failed test result was hidden.

### Review and limitations

Reviewed event ordering, customer conservation, non-preemptive state transitions,
sampling units, schema integration, summary/full equivalence, finite-window metric
denominators, Little's-law correction, lock hashes, documentation links, and preserved
history. No commit or push was performed. Local wheel cache is ignored.

Summary mode remains O(arrivals) per run for exact quantiles and validated observations;
it avoids retained event traces but is not constant-memory streaming. Numerical replay
is verified in the locked Windows environment only. The engine has no abandonment,
preemption, group arrivals, finite waiting capacity, or post-closing availability
schedule. Injected deterministic test callables are marked but not fingerprinted.
Synthetic validation does not establish real-world predictive accuracy.

Phase 1B is complete. Phase 1C needs separate scoping/approval; suggested planning topic
is versioned export/ingestion and validation reporting before controlled research data
generation. No bulk research dataset, ML, API, frontend, paid API, Codespaces, or
personal-data collection was introduced.


## Phase 1C implementation and pilot verification - 2026-12-14

### Authorization and implemented scope

User approved PyArrow, dataset pipeline implementation, one synthetic pilot and a
repeat in a temporary directory. Full research generation remains blocked. Existing
Phase 0/1A/1B history above is preserved verbatim; all 183 tracked tests are unchanged.

Implemented strict generation configuration, label-independent behavioral signatures,
fixed run schedules and global replication/stream isolation; CSV and typed Parquet
codecs; validated staged publication; manifest/file/source hashes; exact environment
inventory; structural quality reports and four CLI commands. Observation-only engine
retention preserves metrics/observations without event traces. Existing arrival-feature
allowlist and schema 1.0.0 are unchanged. Header-only real template and session-aware
adapter require no personal identifiers; no real observations were collected.

Added DATASET_PIPELINE, DATA_COLLECTION_GUIDE, DATASET_CARD, PILOT_DATASET_REPORT and
machine-readable PILOT_EVIDENCE. Updated architecture, dictionary, project plan,
simulation design/validation, README, instructions and dependency procedures.

### Actual verification

- `python -m pytest --tb=short` through the existing .venv: **223 passed in 76.95 s**,
  including the 183 original tests and unchanged replicated statistical criteria.
  The earlier non-statistical run passed 214 tests before five more integrity/empty-run
  tests were added. No seeds/tolerances were changed to make tests pass.
- `python -m ruff check .`: all checks passed. `python -m ruff format --check .`:
  68 files already formatted in the final check. Ruff is not a static type checker.
- `python -m pip check`: no broken requirements found.
- Exact-wheel lock verification with `pip install --no-index --find-links
  .dependency_wheels --require-hashes --ignore-installed --dry-run -r
  requirements/windows-py312.lock`: all 12 pinned distributions resolved and hashes
  checked. Editable install `pip install -e . --no-deps --no-build-isolation` succeeded.
- `tools/verify_pilot.py`: generated and fully validated 3,937 observations, then
  generated/validated a temporary repeat with identical logical digest and hashes for
  CSV, Parquet, splits and both quality artifacts. Temporary repeat removed.
- CLI `inspect`, `validate` and `quality` succeeded on the retained pilot; validate
  reported valid=true and record_count=3937. No full dataset generated.
- `git diff --check`: passed; Git only noted LF/CRLF conversion warnings for two
  source/config files. Ignore checks confirm dataset, wheel cache and .venv exclusion.

Initial restricted pytest/pip operations hit external temporary-directory permissions.
An initial functional test run then found two Parquet failures and eight fixture errors
because Windows lacked timezone-database support. Reading UTC microseconds with the
standard library resolved it without another dependency. Pilot staging and read-only
CLI attempts also hit sandbox permissions; authorized outside-sandbox retries succeeded.
The verified-empty failed staging directory was removed. No failed run is reported as
successful. The generated bundle remains accessible under the normal user context.

### Pilot outcome and measured resources

Fixed seed 2026121401; 21 configurations, seven families, 28 independent runs. Expected
3,864 observations; actual 3,937. Partitions: train 1,744 rows/14 runs, validation
934/7, held-out test 1,259/7. All 345 unfinished records retained: 303 waiting-censored
and 42 in service. Completed 3,592; known waits 3,634; abandoned/unknown zero. Duplicate
IDs zero, CSV/Parquet exact logical equality and all structural checks passed.

First generation: total 23.866649 s, simulation 2.293592 s, CSV 0.453707 s, Parquet
0.236152 s, import/validation 9.200245 s, artifact checksums 0.040079 s, final integrity
validation 10.182020 s. CSV 958,378 bytes; Parquet 204,979 bytes. Python traced peak
7,753,994 bytes; Arrow process-lifetime pool peak 1,138,624 bytes. These exclude some
native/interpreter allocations and are not total RSS. Temporary repeat total 20.656128 s.

Linear 100k-row estimate: 606.2 s, CSV 24.34 MB plus Parquet 5.21 MB; neither runtime
nor full-size memory/storage was measured. Source/environment/checksums and all
configuration-level target counts are in PILOT_EVIDENCE and the bundle manifest.
See PILOT_DATASET_REPORT for memory sensitivity, limitations and detailed tables.

### Dependency inventory and next boundary

Only new distribution: PyArrow 26.0.1, locked to the actual Windows CPython 3.12 wheel.
Existing: Python 3.12.10, queueless 0.1.0 editable, numpy 2.5.5, simpy 4.1.2,
pytest 9.2.0, ruff 0.17.7, setuptools 80.10.2, pip 25.0.1, colorama 0.4.6,
iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0 and Pygments 2.21.0.
No environment was recreated. No pandas, timezone package, Node.js or ML dependency added.

Phase 1C pilot implementation is complete. Future research config proposes 35 behavior
configurations and 700 runs (420 train/70 validation/70 ID test/140 OOD test), expected
97,105 rows. Review the synthetic assumptions and pilot report before separate approval
and removal of the explicit full-generation guard. Keep ID and OOD evaluation distinct.
No full dataset, model, EDA notebook, API, frontend, commit or push was created.


## Phase 1C full research_v1 release - 2026-12-14

The user separately authorized generation of the exact research_v1 configuration.
Previous pilot entries above remain historical records, including their then-current
full-generation restriction. No scenario, seed, closing policy or test tolerance changed.
The generation guard now accepts only the exact approved research_v1 configuration;
other research schedules remain rejected. Progress prints every 25 runs.

Preflight revalidated the pilot (3,937 rows and manifest checksum), environment and
12-wheel hash lock. The research schedule had exactly 700 runs, 35 unique behavioral
signatures and 97,105 expected Poisson arrivals. Run assignments were 420 train,
70 validation, 70 ID test, 140 OOD test. All 1,400 derived arrival/service streams
were distinct; OOD configurations were absent from development and ID test, and ID
test used familiar configurations. The unchanged schedule was then executed once.

Generated and internally validated 97,238 synthetic observations under ignored
`data/synthetic/queueless-research-v1/`; no truncation or rerolling. A second independent
CLI `validate` call passed. CSV/Parquet round trips, checksums, provenance, schema,
fingerprints, split isolation, duplicates, timestamps, counter bounds and per-run
customer conservation passed. Completed 86,636; in service 1,073; still waiting
9,529; known waits 87,709; abandoned and unknown zero. All incomplete records remain.
Per-family/configuration/partition counts and missingness are in RESEARCH_DATASET_REPORT
and machine-readable RESEARCH_DATASET_EVIDENCE. Test outcomes were used only for
structural quality counts, not model or feature selection.

Actual generation: 532.849168 s total; simulation 45.480541 s; CSV 9.515509 s;
Parquet 4.904329 s; import/validation 225.726030 s; final integrity validation
228.626429 s; artifact checksum calculation 0.062228 s. CSV 23,566,819 bytes;
Parquet 5,058,475 bytes. Python traced peak 29,618,125 bytes; Arrow process-lifetime
pool peak 7,918,912 bytes. Neither is total RSS. Prior pilot extrapolation was
606.214 s, 24.34 MB CSV and 5.21 MB Parquet for 100k rows. Actual has 97,238 rows.
No new dependencies were installed.

Frozen manifest SHA-256:
`39410238a5e6915ffb690691d2b6e5479d6088f2619b6d74b10bab0d68d496f3`.
Logical digest:
`7dfa8cb9631e33303ddaa34c771a9b02540038e6d8d087ed7bd90977d9232e27`.
Source revision `d1dcb8fc597cd82c2e2bc784eb54e275d3705424` (dirty), source digest
`ac026b0d5bae88d20a7dd85861b06e016757f700f95194fbae406f13d6d85f35`.
The evidence file is authoritative for source/lock digests, split rows, fingerprints,
file hashes and dependency versions; this prose digest must be checked against it.

Post-generation verification: full `pytest --tb=short` **223 passed in 73.88 s**;
Ruff lint passed; Ruff format reported 69 formatted files; `pip check` found no broken
requirements; lock dry-run checked all 12 hashes; independent dataset CLI validation
passed; `git diff --check` passed with line-ending warnings only; Git confirmed the
research dataset is ignored. All 223 pre-existing tests were preserved. No EDA,
preprocessing fit, ML model, API, frontend, real observation, commit or push was added.
Phase 2 requires its own scope; ID/OOD test sets are reserved for final evaluation.


## Phase 2 scientific EDA - implementation checkpoint (2026-12-14)

User approved Phase 2 with the prerequisite of a committed Phase 1 release and clean
working tree. Verified ff4c665 (research release), 3053dce (pilot) and a clean tree
before edits. Protocol/settings were written before inspecting development outcomes;
LF-normalized protocol SHA-256 is
0c5781bc475c18a573e080691589d245e7652f4f90491c0f06086ac09b9047e8.
Seeds, 2,000 whole-run replicates, support thresholds and 5/15/30-minute horizons
were not changed in response to outcomes. Primary analysis uses training only.
Validation EDA was not performed. ID/OOD outcome analysis is prohibited.

Implemented access/contracts, descriptive/run aggregation, stratified inference,
queueing annotations, survival/restricted outcomes, feature audit, figures and CLI.
Four source notebooks call reusable modules; executed copies remain ignored.
Added 7 direct analysis dependencies; resolver chose Pandas 2.3.3 for Lifelines
compatibility while preserving all original package pins. All 62 downloaded wheels
were hash-locked, installed and verified by an ignore-installed dry run. pip check
passed; editable metadata refreshed without build isolation. Original frozen dataset
generation metadata was not modified.

Initial unit test exposed CRLF versus LF protocol hashing; verification now normalizes
newlines without changing protocol content. Initial report execution failed because
Lifelines returned a scalar for an all-zero-duration survival grid. Normalization and
an explicit regression test fixed it. Scientific review found all-censored bootstrap
bands degenerated to [1,1]; the implementation now reports those intervals undefined.
No seeds, sample sizes, tolerances or statistical methods were relaxed.

An initial successful numerical replay matched the preliminary report. The final
report after the all-censored correction has numerical digest
d79b780501c6ad9aaa4e530374c2bdd99b14a40f187bbfa97ee6201eb14f857e.
Actual final primary time: 76.069755 s, bootstrap/survival/associated calculations
22.244512 s; sampled peak RSS 349,265,920 bytes (50 ms sampling, not exact peak;
notebook processes excluded). Earlier tracemalloc diagnostic: 326.759799 s and
87,000,995 traced bytes; that pre-correction diagnostic is not final evidence.
The final full numerical replay and notebook receipts will be recorded below.

Primary findings: 55,639 training rows / 420 runs / 28 configurations. Known waits
51,682; completed customers 51,108; waiting-censored 3,957 (7.1119%); still in service
574. Known-wait mean 9.636336 min, median 0.464353, pooled P95 51.679027, P99 84.396513.
Equal-run mean 8.525772 [8.038191, 8.987378] min. No valid extremes were deleted.
All interpretations, finite-horizon/censoring caveats, hypothesis identifiability and
Phase 3 recommendations are in EDA_RESEARCH_REPORT; no model was fitted.


### Phase 2 final verification and completion

Final full numerical replay matched digest
`d79b780501c6ad9aaa4e530374c2bdd99b14a40f187bbfa97ee6201eb14f857e`
in 61.888359 s (bootstrap/survival stage 21.800564 s, without tracemalloc).
All four notebooks executed twice from fresh local kernels; all numerical outputs
matched. Eight execution times total 378.554924 s. Per-notebook times and source hashes
are in EDA_EVIDENCE. Source notebooks contain no outputs or absolute user paths;
executed copies and local kernelspec remain under ignored artifacts.

Complete pytest: **248 passed, 2 warnings in 214.82 s**. All original 223 tests remain
unchanged. This test run overlapped read-only dataset verification, so its elapsed time
is not an isolated performance benchmark. Two warnings were empty legends in sparse
figure fixtures. Notebook kernels also emitted unencrypted TCP transport warnings;
no remote notebook server was configured. These warnings did not cause execution
failures. Ruff lint passed; Ruff format checked 92 files; pip check reported no broken
requirements; all 62 wheel hashes were verified; Git whitespace and artifact-ignore
checks passed. No statistical tolerance or replication count was weakened.

Post-analysis full structural validation: valid=true, 97,238 records, original logical
digest 7dfa8cb9631e33303ddaa34c771a9b02540038e6d8d087ed7bd90977d9232e27.
Manifest and all artifact hashes remain unchanged. Original generation metadata,
research/pilot evidence, domain contracts, simulation code, dataset configuration and
all prior progress text were preserved. Analysis source digest matches the final code.

Seven PNG/SVG pairs were generated; three selected pairs are tracked in docs/figures/
phase2. Numerical evidence, protocol, feature catalog and EDA report are complete.
No validation EDA, test-outcome EDA, model training, fitted preprocessing, API, frontend,
commit or push was performed. Phase 2 is complete. Phase 3 readiness is conditional
on defining the prediction estimand, censor-aware evaluation and baseline assumptions;
those recommendations are documented only. Phase 3 has not begun.


## 2026-12-14 — Phase 3A mathematical baselines and evaluation

### Implemented

- Added versioned restricted targets at 5/15/30 minutes, exact known waits and
  service-within-horizon labels. Eligibility uses scheduled potential follow-up and
  excludes abandonment/unknown outcomes as completed waits.
- Added the current-arrival feature allowlist with UTC time-of-day, queue, operational
  and busy counters. Historical per-arrival measurements remain unsupported because
  availability timestamps are not available.
- Added global mean/median, time-bin and queue-state historical summaries with explicit
  native versus fallback coverage, a clipped workload point estimate, and M/M/1 and
  M/M/c Erlang-C utilities including restricted expectation and service probability.
- Added scoped train/validation evaluation, regression/probability metrics, regime
  summaries and 2,000 stratified paired whole-run bootstrap resamples. CLI summaries
  are written only beneath ignored `artifacts/evaluation/`.
- Added target, baseline and evaluation documentation plus versioned config, measured
  report and evidence. No dependencies were installed. Dataset files and split
  assignments were not modified; protected ID/OOD outcomes were not loaded.

### Measured outcomes and verification

- Frozen identity matched the existing manifest SHA-256
  `39410238a5e6915ffb690691d2b6e5479d6088f2619b6d74b10bab0d68d496f3` and logical
  digest `7dfa8cb9631e33303ddaa34c771a9b02540038e6d8d087ed7bd90977d9232e27`.
  The scoped loader returned 55,639 training rows and 9,112 validation rows, consistent
  with frozen partitions.
- Primary eligible counts: 52,612 training; 8,587 validation. Validation restricted
  wait MAE/RMSE: global mean 5.816/6.361 min; global median 5.013/7.519; time-of-day
  5.603/6.215; queue-state with fallback 0.664/1.422; clipped workload 0.748/1.302;
  supported M/M/c 4.419/6.416. M/M/1 was unstable for every row; M/M/c was unavailable
  on 554 validation rows. See `PHASE3A_REPORT.md` for cohort, coverage, uncertainty,
  calibration and limitations.
- Final-code deterministic result digests (runtime excluded): train
  `589dc70f27254f03b349161de6612304f1e776cb6177114705090b5e8c167dcd`; validation
  `47bb461341a5992087aa5493f639de35017d10d3354ffbb314e34bcb3a697c00`. A validation
  repeat matched the digest in 57.23 seconds. Final measured train/validation CLI
  times were 38.02/44.93 seconds.
- A 100 ms psutil process-tree sampler measured validation peak RSS at approximately
  195.7 MiB; measured sampler wall time was 54.99 seconds. This is a sampled estimate,
  not an exact OS peak.
- Focused Phase 3A tests: 10 passed. Full suite: 258 passed, 2 existing empty-legend
  warnings in 104.29 seconds. The first sandboxed full-suite attempt had 30 fixture
  setup errors because Windows temp-directory access was denied; a focused retry passed
  outside that restriction, then the full suite passed using a fresh ignored workspace
  temp directory.
- Ruff format check: 104 files already formatted. Ruff lint passed. `pip check` found
  no broken requirements. `git diff --check` passed. No dependency changes.
- Base revision remains `877f0f235681e45563df13b4b1b15a70929c5f3a`; changes are
  uncommitted. The Windows test temp run and evaluation summaries remain ignored.

### Limitations and next phase boundary

All measured prediction performance is synthetic. Training metrics are resubstitution;
the validation partition does not hold out scenario families/configurations. Pooled
training arrival/service rates are documented fallback parameters, not per-arrival
causal history. Queue-state and workload performance can reflect simulator mechanics.
No real-world predictive accuracy, standalone ML, hybrid model, or ID/OOD test result
is claimed. Phase 3B requires its own scope approval; test partitions stay protected
until Phase 3D.

## 2026-12-14 — Phase 3B standalone machine learning

### Implementation and frozen protocol

- Verified prerequisite HEAD `cfb7f829da64d483e0bb388dde4bbb9bad45d515`; initial tree
  was clean. Implemented only authorized standalone ML and evaluation infrastructure.
- Added arrival-only transformations, fold-local median imputation/scaling, explicit
  missingness/zero-capacity handling, grouped folds, reloadable baseline adapters,
  four regressor families, three restricted/exact-known secondary tasks and three
  independent logistic probability tasks with constant-class fallback.
- Frozen configuration, feature identity, 420-run fold assignments, seeds, source
  inventory, dependencies, comparison pairs and selection rules were recorded before
  fitting. Five folds each contain 336 fitting and 84 held runs. No adaptive search.
- Added partition-filtered Parquet access: protected outcomes never become Python
  training/evaluation objects. Shared physical Arrow row groups may span partitions;
  filtering happens before Python conversion/domain decoding. Unauthorized requests
  fail before file access. The corrupted-protected-outcome regression test passes.
- Added reusable customer/equal-run metrics, common-cohort paired 2,000-resample
  configuration-stratified whole-run intervals, regime reports, clipping, Brier and
  decile calibration, coefficients, grouped permutation, four ablations, learning
  curves and residual summaries. All artifacts remain ignored under `artifacts/ml/`.

### Actual results and resources

- Completed 118 estimator fits and six baseline fits in the verified experiment:
  2 representative, 75 CV, 4 primary refits, 3 secondary, 3 logistic, 20 ablation,
  10 additional learning-curve fits and 1 deterministic selected-ML training replay.
- Training OOF family winners: linear MAE 2.1048; Ridge alpha=0.1 MAE 2.1048;
  forest depth=8/min-leaf=5 MAE 0.4716; XGBoost depth=3/rate=0.05 MAE 0.4772 min.
- Validation Y15 MAE: queue-state 0.6638; workload 0.7479; supported M/M/c 4.4186;
  linear/Ridge 2.1427; forest 0.4858; XGBoost 0.4892 min. The frozen 0.05-minute
  tie band and preference select XGBoost. No validation-driven retuning followed.
  Target coverage is 8,587/9,112; all primary ML predictions are available.
- XGBoost minus queue-state customer-weighted paired MAE difference is -0.1746 min,
  descriptive pointwise 95% CI [-0.2261,-0.1231]. Equal-run difference -0.1663,
  CI [-0.2014,-0.1319]. Reports contain every prescribed comparison and full metrics.
- Secondary MAE: Y5 0.2099, Y30 0.9703, exact-known wait 1.7815 min. Logistic Brier:
  5 min 0.0237, 15 min 0.0192, 30 min 0.0188. Independent horizons violate monotonic
  probability order on 3,256/9,112 arrivals; no repair or survival-model claim is made.
- All 18 persisted baseline/model/secondary prediction arrays matched exactly in
  independent replay. Selected-ML repeated training also matched exactly.
  Numerical digest: `be5470c04f4c987996860f463f442117d6c339688da18ed5c7f44e0b536b73ac`.
- Verified experiment wall time 317.27 s; sampled worker peak RSS 343.11 MiB at 50 ms
  intervals (not an exact OS peak). Representative forest/XGBoost fits on 10,448 rows
  took 1.509/0.580 s. Independent XGBoost warm single median/P95 9.70/12.00 ms;
  1,024-row batch median/P95 12.61/13.97 ms. Reload plus first prediction 18.30 ms
  in an already-imported process, not cold process startup.

### Failed checks, corrections and dependency evidence

- First experiment stopped at exact forest artifact verification after 80 estimator
  and six baseline fits, in 273.297 s. Parallel tree summation differed by up to
  5.33e-15. Forest now fits with two threads and predicts with one; equality was not
  relaxed. Grid, seeds, folds and selection rules were unchanged. Failure receipts
  are preserved. Total actual fits across attempts: 198 estimator and 12 baseline.
  Reserving 300 s for the first attempt/diagnosis gives 617.27 s cumulative experiment
  budget use, below the two-hour limit. No experiment stage remains incomplete.
- Three logistic fits emitted the scikit-learn C deprecation warning, with no
  convergence failure. C=1 is supported by the pinned release; future migration to
  its replacement parameter is documented, not used as a reason to rerun/tune.
- Constrained binary-wheel resolution added scikit-learn 1.10.0, XGBoost 3.4.1,
  joblib 1.6.0, threadpoolctl 3.8.0 and cloudpickle 3.1.3. All prior pins retained.
  The Windows/CPython 3.12 lock now has 67 distributions and hashes. Full local-wheel
  `--ignore-installed --dry-run --require-hashes` verification passed; installation
  used the lock. Editable package metadata refreshed with `--no-deps --no-build-isolation`.
- Initial sandbox resolver/install attempts failed on access and temporary-directory
  restrictions; passing hash-pinned constraints directly also triggered incomplete
  hash-mode resolution. A version-only constraints copy was used for resolution,
  followed by wheel hashing and full lock verification. These were not recorded as
  successful installations. No GPU packages or interpretability dependencies added.

### Final verification and boundary

- Focused new tests: 25 passed in 6.20 s. Final full suite:
  `& .\.venv\Scripts\python.exe -m pytest -q --basetemp artifacts/ml/pytest-final-3b`
  **283 passed in 110.37 s**, no warnings, preserving all 258 previous tests.
  Windows sandbox temp-access failures during focused development were resolved by
  running tests with authorized access and fresh ignored local temp directories.
- `python -m ruff check .`: passed; `python -m ruff format --check .`: 123 files
  already formatted (all commands used the existing `.venv` interpreter).
  `python -m pip check`: no broken requirements. `git diff --check`: passed; Git
  emits an informational LF-to-CRLF conversion warning for FEATURE_AVAILABILITY.
  Existing analysis empty-legend warnings were removed with conditional legend calls.
- Dataset logical digest remains
  `7dfa8cb9631e33303ddaa34c771a9b02540038e6d8d087ed7bd90977d9232e27`.
  Manifest SHA-256 remains
  `39410238a5e6915ffb690691d2b6e5479d6088f2619b6d74b10bab0d68d496f3`.
  Manifest, CSV, Parquet and splits byte hashes match before/after. Partitions remain
  55,639 train / 9,112 validation / 9,099 ID / 23,388 OOD; no test outcomes inspected.
- ML_PROTOCOL, PHASE3B_REPORT, PHASE3B_EVIDENCE and MODEL_CARD contain measured
  evidence. Prior history remains intact. HEAD is unchanged; work is uncommitted.
  Artifact, wheel-cache and virtual-environment ignore checks pass.
- Findings are synthetic, selection-influenced development evidence. Exact-known
  waits are selection-biased; missingness robustness, held-configuration performance
  and real-world accuracy remain unmeasured. Probability horizons are not a coherent
  survival curve. No cross-platform reproducibility is claimed. Phase 3C requires
  separate approval; ID/OOD outcomes remain protected until Phase 3D.

## Phase 3C Stage 3 (2026-12-14)

Corrected Stage 1–2 provenance through an append-only sidecar: original protocol
receipt hash `fbc28805f3f97f00cfad66cd3fc66849dd7aba7bc98a7389394a786138c4f74c`,
actual base commit `d99ab3c`, and verified source hashes. Original receipt and
models remain unchanged; no metadata repair retraining occurred.

Implemented a separate 90% Y15 interval model with deterministic whole-run,
configuration-stratified calibration. Point fit: 336 runs/42,059 scoreable rows;
calibration: 84 runs/10,553 scoreable rows. Validation: 89.94% marginal coverage
over 8,587 scoreable rows, mean width 2.167 minutes. Queue-length 1–2 and 3+
coverage was only 79.04% and 80.28%; see PHASE3C_STAGE3.md for assumptions and
all regimes. Reload equality passed. Ten focused tests passed in 2.56 seconds;
focused Ruff lint/format and Git whitespace checks passed. The initial sandboxed
test attempt failed due to local temp-directory permissions and was rerun with an
authorized local temp directory. Full suite deferred as requested. No protected
test outcomes, dependencies, commits or pushes.

## Phase 3C Stage 4 (2026-12-14)

Implemented three conditional service-start hazards with explicit interval risk
sets and cumulative probabilities constrained to monotone `[0,1]` values.
Training-only at-risk counts were 54,621, 19,527 and 12,735. On the same
scoreable validation cohorts as Phase 3B independent logits, Brier scores were
0.023669/0.019099/0.018484 versus 0.023669/0.019234/0.018767.
Ordering violations fell from 3,256 to zero. Full results, equal-run scores,
coverage, fixed calibration bins and timings are in PHASE3C_STAGE4.md and the
ignored Stage 4 result receipt. Artifact replay matched exactly. Three focused
tests passed in 2.58 s with three known scikit-learn `C` deprecation warnings;
focused Ruff lint/format and Git whitespace checks passed. Initial sandbox
test-temp access failed and was resolved by authorized focused rerun. Full suite
remains deferred until Phase 3C completion. No ID/OOD outcome access, dataset
change, new dependency, commit or push.

## Phase 3C final verification (2026-12-14)

Consolidated existing Stage 1–4 receipts into PHASE3C_REPORT.md and
PHASE3C_EVIDENCE.json without fitting or tuning. Standalone XGBoost remains the
development candidate; both hybrids and the separate interval/survival artifacts
are frozen for Phase 3D. The two hybrid validation MAEs (0.4928/0.4917) did not
beat standalone XGBoost (0.4892). Nominal 90% intervals covered 89.94% overall,
about 80% for nonempty queues. Independent horizon violations fell from 3,256
to zero. All are synthetic selection-influenced development findings.

Read-only verification matched the frozen research_v1 manifest/CSV/Parquet/split
hashes and original Phase 3B artifact checksums; confirmed the original Stage 1–2
receipt SHA-256 and append-only correction with actual base commit/source hashes;
confirmed 84 calibration runs disjoint from 336 point-fit runs; rejected ID/OOD
partition requests; and replayed both hybrids, interval and survival predictions
exactly from saved artifacts. No protected outcomes were opened.

Complete suite: **296 passed, 3 warnings in 89.05 s**. The warnings are the known
scikit-learn 1.10.0 logistic `C` deprecation (no convergence failures). The
suggested minimum 303 counted overlapping focused runs as distinct tests: the
actual prior 283 plus 13 new collected Phase 3C tests equals 296. No tests were
removed or weakened. Ruff lint passed; Ruff format check passed; `pip check`
reported no broken requirements; Windows/Python 3.12 cached-wheel
`--dry-run --ignore-installed --require-hashes --no-index` succeeded; `git diff
--check` passed with only an informational LF/CRLF warning. No new dependencies,
dataset regeneration, model fit, commit or push during finalization.

Phase 3C is complete. Phase 3D needs separate approval and a frozen plan before
opening ID/OOD outcomes; do not select or alter candidates using test results.

## Phase 3D protocol implementation (2026-12-14)

Verified clean base commit `f30c2ab`, frozen research_v1 manifest SHA-256
`39410238a5e6915ffb690691d2b6e5479d6088f2619b6d74b10bab0d68d496f3`
and logical digest `7dfa8cb9631e33303ddaa34c771a9b02540038e6d8d087ed7bd90977d9232e27`.
Read split metadata only: 70 ID and 140 OOD runs; prior dataset report lists
9,099/23,388 observations. No ID/OOD outcomes were decoded.

Added versioned Phase 3D config with exact dataset/artifact SHA-256 identities,
preselected standalone XGBoost, primary customer-weighted Y15 MAE comparison to
queue-state, 0.05-minute practical threshold, 2,000 whole-run bootstrap seed,
secondary descriptive comparisons, slices, minimum support and safe relative
degradation. Config SHA-256 is pinned in the dedicated evaluator before access.
The final CLI has read-only hash verification and a separate explicit test-execution
path; regular development loaders retain protected-partition rejection.

Six controlled-fixture protocol/access tests passed in 4.69 seconds. Focused Ruff
lint and format checks passed. No actual final test execution, fitting, tuning,
recalibration, dependency change, dataset write, commit or push. The protocol and
implementation are ready for pre-evaluation review and commit; explicit test-run
authorization is still required.

## Phase 3C Stages 1–2 (2026-12-14)

Approved residual-only scope on prerequisite commit `d99ab3c`. Added a versioned
protocol, nested whole-run cross-fitting, a reusable baseline-plus-residual interface,
two trained XGBoost residual hybrids, and reloadable local artifacts. Actual OOF,
validation, clipping and paired results are in PHASE3C_STAGE12.md and ignored
machine-readable experiment receipts. The standalone XGBoost control had lower
validation MAE than either hybrid. Seven focused tests passed in 2.53 seconds;
focused Ruff lint/format and Git whitespace checks passed. All previous 283 tests
remain in place; the full suite is explicitly deferred. No dataset regeneration,
protected test outcome access, uncertainty model, survival model, commit or push.

## Phase 3D final evaluation (2026-12-14)

Verified clean pre-evaluation commit `51cae93` and frozen protocol SHA-256
`8486aced37f4eb2ce18497f32871e29f3b8b0b8951d4493b1a1e1c5ae1547ff9`.
Dedicated hash verification passed before ID/OOD decoding and again afterward.
Executed ID and OOD separately, once each, with no fitting/tuning/recalibration.
ID had 8,623 scoreable Y15 targets of 9,099 arrivals; OOD 22,181 of 23,388.

Preselected XGBoost Y15 MAE was 0.5089 ID and 0.5605 OOD (+10.13%). Its primary
paired MAE differences versus queue-state were -0.1177 min [95% CI -0.1290,
-0.1064] and -0.4853 [-0.6512,-0.3340]; both met the frozen upper-CI<-0.05
practical-improvement rule. Forest had slightly lower test MAE (0.4972/0.5547),
but the candidate was not changed. Queue-state native OOD coverage was only
95.21%; fallback-augmented OOD MAE was 1.0457 versus native-only 0.6115 on its
smaller cohort. All secondary comparisons remain descriptive and unadjusted.

The separate nominal-90% interval covered 89.63% ID and 87.84% OOD; nonempty
queue coverage was lower, reaching 71.24% for OOD queue lengths 1–2. Independent
horizon ordering violations were 3,330 ID and 3,741 OOD; coherent model had zero
in both. ID/OOD runtimes were 15.79/22.45 s; peak sampled process-tree RSS
214.4/232.8 MiB at 100 ms intervals. Both partitions replayed to identical
deterministic result digests from frozen artifacts.

One reporting defect was found after execution: raw receipts exposed interval
slice metrics below the protocol's 30-customer/5-run minimum. Original receipts
are preserved; consolidated PHASE3D_EVIDENCE and PHASE3D_REPORT suppress those
metrics using the frozen rule. No model or protocol decision changed. The report,
evidence, CSV table and PNG/SVG figures are reproducible from saved receipts.

Complete pytest suite: **302 passed, three known scikit-learn logistic C
deprecation warnings, 114.32 s**. Ruff lint/format passed (146 formatted files),
`pip check` passed, Windows/Python 3.12 cached-wheel hash-lock dry run passed,
and `git diff --check` passed with an informational CRLF warning. Dataset and
artifact hashes remained unchanged. No new dependency, dataset change, commit or
push. Findings remain synthetic; no real-world predictive accuracy is claimed.

## Phase 4A API foundation (2026-12-14)

Started from clean commit `ef9da84`. Added FastAPI application factory, lifespan,
versioned health/readiness routes, strict arrival and response contracts, validated
environment settings, restricted CORS, request IDs, metadata-only structured request
logs, safe errors and batch size limits. Prediction routes validate inputs and return
503 while model integration is unavailable. Readiness returns 503 while model or
database integration is unavailable; no artifact is loaded and no database is opened.

Installed 16 new distributions from downloaded wheels; the 17 downloaded wheels
include the existing typing-extensions version. Direct versions: FastAPI 0.168.0,
Uvicorn 0.56.0, Pydantic 2.14.4, Starlette 1.10.0 and HTTPX 0.29.0. Added exact
Windows/CPython 3.12 wheel SHA-256 entries without changing prior pins. Local
verification matched all 17 downloaded wheel hashes to lock entries. Hash-locked
pip dry-run with installed packages passed; this does not independently rehash
previously installed packages. `pip check`, Ruff lint/format and `git diff --check`
passed. Focused API tests: 12 passed, one Starlette HTTPX deprecation warning.

The first full suite attempt under the filesystem sandbox had 270 passed and 44
pytest fixture setup errors from WinError 5 on the external temporary directory.
An attempt with an in-workspace pytest base directory also hit WinError 5. The
approved elevated full run passed: **314 tests, four warnings, 116.90 seconds**.
Warnings were one Starlette HTTPX test-client deprecation and three existing
scikit-learn logistic C deprecations. No dataset, model, or protected test outcome
access occurred. Phase 4B artifact integration and Phase 4C database integration
remain pending; readiness and prediction responses intentionally report unavailability.
Editable package metadata refresh initially failed on sandbox temp permissions,
then succeeded with elevated filesystem access. Final `pip check` and whitespace
check passed; the focused API suite passed again after the last code edits.

## Phase 4B verified ML inference (2026-12-14)

Retained the frozen Phase 3D protocol and candidate hashes. Verified the three
unchanged local artifact bytes before loading: standalone XGBoost
`3b4d6cabbd25040a057f95e5bae417be784459e2220234ac6cffd9c3ddbc03b0`,
separate interval model
`c6fedb3193b169bb4155da1ddb0d02d3bd611ec9a4137fdaa20c47ddb88dd4b9`,
and coherent survival model
`db3781d1c8cba3f2336e5db9eaed0b0e4a9897294507c79dd924d55c913ed010`.
Startup also verifies frozen protocol, feature identity, metadata and model
structure. No protected observations, training, artifact modification, dataset
change or dependency installation occurred.

Added `ml.serving` verification/prediction adapter, `services.prediction` arrival
feature orchestration, model startup lifespan integration, prediction and model
metadata endpoints, nested response contracts, focused tests, API documentation
and a repeatable controlled-input latency script. Model readiness is independent
of database readiness. Current-arrival prediction works with verified models;
overall readiness remains 503 until a database exists. Unknown measurements stay
missing; zero operational counters return a controlled unsupported-state error.

The generated example in `docs/API.md` was compared for parsed JSON equality
with an in-process API response. Final warm benchmark (`TestClient`, INFO request
logging disabled, one warm-up call): 30 singles median **42.22 ms**, P95
**51.86 ms**; 20 batches of 32 median **46.09 ms**, P95 **50.16 ms** per batch.
An earlier run measured 111.08/117.76 ms medians; timing is variable and
test-harness-dependent.
Focused tests: **24 passed, one Starlette
HTTPX deprecation warning**. Collection: **326 tests** (314 prior plus twelve new).
Ruff lint/format and Git whitespace checks passed. Full regression execution
was not requested for 4B. No commit or push.

## Phase 4C operational SQLite engineering (2026-12-14)

Added a new aggregate snapshot contract separate from customer-level
`QueueObservation`, operational location records, a repository protocol, SQLite
adapter, versioned migration 001, and a queue-status freshness service. SQLite
stores UTC measurement/ingestion timestamps, nullable counts, source/provenance,
measurement method and derived status. Foreign keys, count/capacity checks,
source-kind checks, duplicate rejection, measurement-time indexing, short
connections and explicit transactions are active. The API exposes location list,
location detail, queue status, and authenticated aggregate observation ingestion.
Public writes are disabled when no operator token is configured. No automatic
database creation or demo seed occurs at API startup.

`python -m queueless.storage --database .venv/phase4c_demo.sqlite3 init` created
the local test database, and the explicit `seed-demo` command inserted two fixed
fictional synthetic snapshots. A local in-process API call returned 200 overall
readiness with verified models and the initialized database; the demo queue
status reported `source_type: synthetic` and `freshness_status: synthetic_demo`.
The captured location/status examples are in `docs/API.md`. The demo file is
inside ignored `.venv` and is not a research dataset.

Focused SQLite/API tests: **40 passed, one Starlette HTTPX deprecation warning**.
Collection: **342 tests** (all 326 prior plus 16 new). An initial Ruff format
check found two test files needing formatting; they were formatted and final
Ruff lint/format passed. `pip check` and Git whitespace checks passed. A local
wheel built successfully and contained `migrations/001_initial.sql`. No new
dependencies, research dataset changes, model artifact changes, protected test
outcome access, commit or push. Full regression execution was not requested for
4C. Phase 4D remains for stronger authentication, analytics and operational
verification; real-world validation remains absent.

## Phase 4D backend completion (2026-12-15 IST)

Implemented operator-only historical aggregate-snapshot analytics with bounded
UTC half-open windows, 15/30/60-minute buckets, observed queue and counter
summaries, occupancy, missingness, provenance and synthetic/real separation.
No actual wait, throughput or arrival-rate estimates are inferred from snapshots.
The shared operator token is compared in constant time, fails closed, and is
redacted from settings representation and request logs. Request bodies, batch
size, analytics ranges and per-process request rate are bounded. OpenAPI can be
disabled; CORS still defaults to no allowed origins. SQLite has a 5-second busy
timeout and controlled 503 responses. Added a safe `.env.example` and a
controlled synthetic workflow verifier.

Focused new tests: 8 passed. The complete suite: **350 passed, 4 warnings in
128.70 seconds**; warnings were one Starlette/HTTPX deprecation and three
scikit-learn logistic parameter deprecations. The first sandboxed focused run
had 11 pytest temp-directory setup errors; using approved elevated filesystem
access resolved them without changing tests. Ruff lint and format passed after
formatting the two Phase 4D repository changes. `pip check` and Git whitespace
checks passed. Full `--ignore-installed --dry-run --require-hashes` verification
of the Windows/Python 3.12 lock passed using cached local wheels; no package was
installed. A local wheel built and contained the SQL migration and analytics
module. The first sandboxed wheel build failed because pip's temp directory was
denied; the elevated retry succeeded.

The explicit local `.venv/phase4d_demo.sqlite3` init and seed commands created
two fixed fictional synthetic snapshots. In-process API startup loaded verified
frozen models and returned HTTP 200 for readiness, location, queue status,
current prediction and authorized analytics. The demo queue was labeled
`synthetic_demo`/`synthetic`. Repeated prediction JSON was identical. Frozen
protocol and three artifact hashes matched; the dataset manifest hash matched
its research evidence; ordinary development `Scope` rejected both ID/OOD test
partitions. No protected outcomes, model artifacts or research data were changed.
No commit or push. See BACKEND_REPORT and BACKEND_EVIDENCE for details.

## Phase 5A frontend foundation (2026-12-15 IST)

Started from clean commit `aa028b6`; no backend, model or research dataset files
were changed. The installed Node.js `v26.15.0` is on the Node 26 LTS line and
`npm.cmd` is `11.21.3`. PowerShell blocks `npm.ps1`; no execution-policy change
or Node installation was made. npm's local configuration was offline and the
sandbox refused registry access, so the approved dependency install and audit
used an explicit online npm invocation with elevated network access. The final
package lock records the resolved versions. `npm ls --all --omit=optional`
returned exit 0; registry `npm audit --json` reported zero vulnerabilities.

Created a React 19/strict TypeScript/Vite 8/Tailwind 4 foundation with React
Router 7, TanStack Query 5, Lucide React, Zod 4 runtime API validation, Vitest,
Testing Library and Biome. Recharts and Playwright were deferred. Added the
QueueLess emerald/teal/slate design tokens, responsive shell, skip link,
visible keyboard focus, reduced-motion behavior, shared loading/empty/error
states and five visibly incomplete routes. No fake queue measurements,
predictions or analytics are rendered. The typed client defaults to `/api/v1`,
parses responses and controlled errors, supports cancellation/timeouts and
retries transient GET requests at most once; POST requests are never retried.
The Vite proxy reads server-side `QUEUELESS_DEV_API_TARGET` from the ignored
local environment and supports backend ports 8000 and 8001.

Final frontend checks: `npm.cmd run typecheck` passed; `npm.cmd run lint`
passed (13 files); `npm.cmd test` passed **14 tests in 3 files**; production
build passed. Output: HTML 0.58 kB (gzip 0.34), CSS 17.78 kB (gzip 4.62),
JavaScript 293.70 kB (gzip 93.00). A live backend on port 8001 returned
`{"status":"alive"}` directly and through the Vite proxy on port 5173.
Backend pytest collection remained **350 tests**; the full backend suite was
not rerun because backend code was unchanged. `frontend/node_modules`, `dist`
and `.env.local` are ignored. No operator secret entered the bundle or source.

The first frontend check found two syntax errors and a Tailwind parser setting;
these were fixed before the passing run. The first sandboxed Vitest run could
not spawn workers (`EPERM`); the elevated run passed without test changes.
No commit or push. Phase 5B customer experience remains unimplemented.

## Phase 5B customer experience (2026-12-15 IST)

Implemented the landing page, API-backed customer dashboard and location detail
page using the existing React shell, design tokens, typed client and Zod contracts.
The landing page cites frozen Phase 3D synthetic XGBoost Y15 MAE values (0.5089
minutes ID and 0.5605 minutes held-configuration OOD, on scoreable simulated
arrivals) with their scope and limitations. It displays no invented live metrics.
The dashboard lists only API locations, fetches statuses with at most four
concurrent requests, and offers search, source/state filters and manual refresh.
Null measurements, stale states, synthetic provenance and API failures remain
explicit. Location details show both UTC timestamps and provenance.

The explicit prediction action submits the exact recorded measurement timestamp
with arrival-time queue and counter measurements. Synthetic and stale input is
labeled as a demo or historical scenario. A changed snapshot discards its old
prediction and aborts obsolete work. Restricted Y15 from standalone XGBoost is
separate from the interval artifact's point and bounds; ordered service-start
probabilities use accessible CSS bars. No forecasting, wait guarantees, operator
dashboard, model changes, backend contract changes or new dependencies were added.

Final frontend checks: `npm.cmd run typecheck` passed; `npm.cmd run lint` passed
(23 files); `npm.cmd test` passed **22 tests in 4 files** (the original 14 plus
8 new tests); `npm.cmd run build` passed. Output: HTML 0.58 kB (gzip 0.34), CSS
26.18 kB (gzip 5.96), JavaScript 434.12 kB (gzip 131.41). Initial checks found
one outdated Phase 5A assertion, two fixture typing errors and a semantic lint
error; all were corrected before the passing run.

Live local integration through the Vite proxy on port 5174 reached the existing
seeded `.venv/phase4d_demo.sqlite3` backend on port 8001: health 200, readiness
200 with model/database ready, one fictional `demo_canteen` location, and a
`synthetic`/`synthetic_demo` snapshot measured `2026-01-15T12:03:00Z` with queue
4 and three operational/busy counters. An explicit POST using that recorded time
returned restricted Y15 6.5480 minutes, separate interval point 4.8671 and
bounds 3.2189–6.5154 minutes, plus service-start probabilities 0.01618,
0.01770 and 0.01770 at 5/15/30 minutes. These are synthetic demonstration
outputs, not measured waiting times or real-world validation. Port 5173 was
already occupied by an earlier Vite process; a second instance used Vite's
documented `--bypass-lock` flag on 5174 for verification and was stopped. The
existing backend process was not modified. No commit or push.

## Phase 5C operator dashboard (2026-12-15 IST)

Added a lazily loaded operator route, with a further lazy chart chunk for
Recharts. Access uses the existing backend shared-token boundary: masked input,
component-memory token, authorization-header-only transmission, canceled private
requests and removed private query cache on exit/unmount. Unauthorized or
disabled responses return to the access screen. No token is placed in
`VITE_*`, URLs, browser storage, source, demo data or logs. This is not per-user
production authentication.

The operator workspace selects locations and validates UTC windows of at most
31 days and 1,000 buckets at supported 15/30/60-minute widths. It shows the
existing API's observation-weighted queue summaries, peak measured buckets,
overall counter utilization where defined, measurement counts, missingness,
provenance and source scope. Charts preserve null gaps, use straight observed
segments, and include text alternatives and exact bucket values. The API does
not provide per-bucket counter utilization, so the utilization chart shows only
the overall observed mean. No wait, throughput or arrival-rate values are
inferred from aggregate snapshots. Source mismatches are rejected.

The real-only ingestion form uses the existing aggregate observation contract,
requires an anonymous UUID4 provenance reference and explicit confirmation,
validates nullable counts and counter consistency, and never retries POSTs.
Synthetic demo locations are excluded. A 401/403 ingestion response ends the
operator session. No real operational record was written during verification.

Recharts **3.11.3** was the only new direct dependency. npm registry metadata
listed React 19 and Node 26 as compatible. `npm install` added 37 transitive
packages and updated `frontend/package-lock.json`; `npm ls --all --omit=optional`
exited 0. The registry audit reported **zero vulnerabilities**. Final frontend
checks: typecheck passed, Biome lint passed, **34 tests in 5 files passed**,
production build passed, and Git whitespace check passed. Final build output:
HTML 0.58 kB (gzip 0.34), CSS 27.52 kB (gzip 6.17), initial JavaScript
436.80 kB (gzip 132.63), operator route chunk 12.33 kB (gzip 3.98), and lazy
analytics/Recharts chunk 461.77 kB (gzip 129.72). The chart dependency does
not load on customer routes.

A read-only authorized analytics call to the explicitly seeded fictional
`.venv/phase4d_demo.sqlite3` backend returned readiness `ready`, synthetic
source, two measurements in one of four 15-minute buckets, mean queue 3,
maximum queue 4, mean observed utilization 0.8333, and null mean for an empty
bucket. A local verification attempt initially failed because the installed
PowerShell lacked a static random-byte helper; an instance-based secure random
generator succeeded on retry. The ephemeral token was not printed or stored,
the temporary test server was stopped, and no demo or research data changed.
No backend contract, model, dataset, commit or push was made.

## Phase 5D research transparency and final frontend verification (2026-12-15 IST)

Completed `/research` with frozen synthetic dataset, baseline, standalone ML,
hybrid, ID/OOD, interval and probability evidence. Curated displayed values are
checked against tracked evidence JSON. Charts and the research route are lazy;
all charts have exact text alternatives and no animation. The page keeps
validation and protected evaluation separate and explicitly reports the
negative hybrid result, interval undercoverage and lack of real-world proof.

Polished route metadata, favicon and responsive navigation. Playwright 1.66.0
and its Chromium headless shell were added for browser verification. Six browser
workflows passed against a disposable, explicitly seeded synthetic SQLite
backend with a generated test-only operator token. Real ingestion used an
intercepted controlled fixture. Seven desktop/mobile screenshots were saved in
ignored `artifacts/frontend/screenshots/`; no credentials were captured.

Final checks: frontend typecheck, Biome lint and format passed; **39 Vitest
tests in six files passed**; **six Chromium tests passed**; Vite production
build passed; dependency tree resolved; npm audit reported zero vulnerabilities.
Initial JS was 437.79 kB (gzip 132.88); research route 17.54 kB (5.67),
research charts 9.31 kB (3.40), shared deferred Recharts bar chart 436.04 kB
(123.25). Full backend pytest passed **350 tests with four existing warnings**;
Ruff lint and format, pip check, Git whitespace and the Windows Python 3.12
hash-lock dry run passed. All four frozen dataset files, ten candidate artifacts
and the Phase 3D protocol matched their recorded SHA-256 values.

The first sandboxed Vitest full-suite attempt failed to spawn workers (`EPERM`);
the elevated rerun passed. An initial read-only hash command had PowerShell
quoting error; the corrected rerun passed. These were tooling issues, and no
test or frozen scientific decision was weakened. No model, research dataset,
backend contract, real observation, deployment, commit or push was made. See
FRONTEND_REPORT.md and FRONTEND_EVIDENCE.json for browser coverage, bundle
measurements, accessibility findings and remaining production blockers.

## Phase 6A local containerization and Prompt #033B audit (2026-12-15 IST)

Base commit `3c74ab2` was clean before work. Docker Engine 29.10.1 and Compose
5.8.1 ran Linux x86-64 containers with 16 logical CPUs and 7.461 GiB daemon
memory. Docker images were digest-pinned; no Docker resource settings changed.

Added a 27-wheel Linux/Python 3.12 serving hash lock, validated by a fresh
Linux container install with `--require-hashes` and passing `pip check`.
CPU-only XGBoost 3.4.1 avoided its GPU communication dependency. The non-root
backend and frontend multi-stage images built successfully. Eight frozen
serving files were staged under ignored `artifacts/deployment/phase6a_v1/`
and verified against a tracked SHA-256 manifest. A backend image without the
artifact mount rejected loading before deserialization. Container replay of
the controlled synthetic prediction exactly matched Windows output.

SQLite schema initialization and fictional seeding were explicit commands.
The first init attempt used the CLI's default relative path and failed on the
read-only root filesystem; passing the mounted volume path succeeded. The
Compose stack became healthy. Loopback `/`, `/research` and readiness returned
HTTP 200; protected analytics and ingestion without a token returned HTTP 403.
The backend had no published host port. The synthetic observation and readiness
survived a backend restart. Thirty serial synthetic requests replayed within
1e-9 of the expected point in 1.69 s including PowerShell client overhead.
Sampled backend memory ranged from about 131.5 MiB idle to 148 MiB during
the run; frontend ranged from about 4.4 to 5.156 MiB. Samples are not peaks.
The local stack was stopped with `docker compose down`; its named volume remains.

Prompt #033B's controlled demo was reproduced. Direct artifacts, API response,
positive-class selection, hazard reconstruction, arrival feature transforms
and frontend percent formatting agreed. The independent survival probabilities
imply restricted Y15 at least 14.742082 min while standalone XGBoost returns
6.548007 min. Among 9,112 permitted validation arrivals, 2,946 standalone
predictions lay outside probability-implied feasible bounds. This is a genuine
cross-model disagreement and a **public-release blocker**; no model was changed
or protected ID/OOD outcome accessed. See CROSS_MODEL_CONSISTENCY.md.

Focused artifact and inference tests: **14 passed, one existing Starlette/httpx
deprecation warning**; the existing smoke test passed separately. Ruff lint
and format passed (180 Python files), `pip
check` passed, Compose config passed and Git whitespace check passed. The first
sandboxed pytest attempt could not access its temporary directory; the
authorized rerun passed. Initial PowerShell static-route checks failed due to
this host's `Invoke-WebRequest` behavior, then `curl.exe` confirmed the routes.
An exact floating-point comparison in a load script was replaced with a
1e-9 replay tolerance; the corrected 30-request run passed. No full regression
suite was rerun in this stage. No real data, dataset regeneration, model
training, external deployment, commit or push occurred. Stage 6B CI and a
trusted clean-checkout artifact distribution channel remain unimplemented.

### Phase 6A follow-up: approved cross-model consistency guard (2026-12-15 IST)

Implemented a pure necessary feasibility test with 1e-9 minute slack after
probability bound and monotonicity checks. The serving layer leaves both frozen
point estimates intact, withholds incompatible standalone-associated
probabilities, and reports the interval-point status independently. The
frontend renders unavailable, not zero. A validation-only audit found 2,946
standalone violations, 2,905 interval-point violations and 2,315 joint
violations in 9,112 inputs; 6,166 guarded probability outputs remain available.
See CROSS_MODEL_CONSISTENCY and CROSS_MODEL_GUARD_EVIDENCE. No protected ID/OOD
outcomes were opened; the original Phase 3D evidence was not changed.

Commands/results: `.venv/Scripts/python.exe -m pytest -q` passed **361 tests**
with four existing dependency warnings; `npm.cmd test` passed **41 tests**;
`npm.cmd run test:e2e` passed **six Chromium workflows**. Frontend typecheck,
Biome lint and production build passed. Focused guard/API tests passed 21.
`docker compose build` and `docker compose up -d` succeeded; local readiness
was HTTP 200 and synthetic demo probabilities were withheld with explicit
reason. `tools/check_container_guard_parity.py` reported exact Windows/Linux
parity for one withheld and one available input. Docker samples were 146.3–
151.7 MiB backend and 4.949–5.977 MiB frontend, not peaks. `docker compose
down` stopped the local stack and preserved its named volume. Trusted model
bundle/protocol and frozen dataset hashes verified. No dependency, model,
research data, CI/CD, commit, push or public deployment change occurred.
Remaining: trusted clean-checkout artifact distribution, production security
controls and real-world validation.

### Phase 6B: CI/CD and clean-checkout verification (2026-12-15 IST)

Starting commit `31e48ea` had a clean working tree. Added public, SHA-pinned,
read-only GitHub Actions checks for Windows artifact-free Python, Linux
frontend and Docker builds; added a separate main-only trusted workflow that
requires an offline protected store. Eight frozen-model tests are explicitly
marked, leaving 358 artifact-free out of 366 collected backend tests. Added
hash-first trusted model staging, portable Playwright executable selection,
OS-temp fictional browser database and LF checkout attributes. No existing
test or scientific decision was removed or weakened.

Actual local checks: clean tracked clone at `31e48ea` had no ignored models
or dataset. The uncommitted Phase 6B code overlay passed **358 artifact-free
tests** with eight deselected and four dependency warnings. After eight
model files and the frozen research identity were hash-verified, the full
temporary-checkout run passed **366 backend tests** with four warnings. A
fresh local-cache `npm ci` in that checkout, frontend typecheck/lint/format,
**41 unit tests**, production build and registry audit passed with zero
reported vulnerabilities. All **six Chromium workflows** passed on Windows.
Both clean-source Docker images built; Linux image `pip check` and protocol
hash passed. Local Compose readiness and the synthetic guarded demo passed;
the stack was stopped. The dataset was hashed, not copied or opened for test
outcome analysis. See PHASE6B_REPORT and PHASE6B_EVIDENCE for actual details.

The first default Windows clone changed frozen protocol bytes to CRLF and
Biome rejected CRLF frontend files. `.gitattributes` addresses this. A missed
artifact prerequisite in an analytics test was marked; one temporary Windows
rename failed once, then passed unchanged in a focused rerun and both final
suites. GitHub-hosted Actions and a trusted self-hosted runner were not run.
No model/data change, new dependency, commit, push or deployment occurred.
The two workflows passed local actionlint 1.7.12 after declaring the custom
`queueless-trusted` label in `.github/actionlint.yaml`.

## Phase 6C — local synthetic demonstration (2026-12-15)

Starting commit `b2366dc` had a clean working tree. A separate clean Git
checkout of tracked files contained neither ignored models nor the research
dataset. Using the existing Windows virtual environment with `PYTHONPATH`
pointing at that checkout, artifact-free pytest passed **358**, deselected
eight frozen-model tests, and reported four dependency warnings in 91.89 s.
Fresh local-cache `npm ci`, typecheck, lint, format, 41 unit tests and build
passed there. This was not a fresh Windows hash-lock installation and no
GitHub-hosted workflow ran.

Added the explicit `compose.demo.yaml` public-local profile and separate
`compose.operator.yaml` test profile, an opt-in 20-snapshot fictional history,
and an eight-file deterministic trusted release archive. The archive is
130,658 bytes (SHA-256 `9bf6f07cf0ab74c4a1c48d5cc6ebaeec043d6744dc7197f8e2083d8fdec7313b`).
Its pinned contents were provisioned into the isolated checkout and verified.
The fixed two-snapshot demo and all frozen research/model files remain intact.

Container Chromium first exposed JavaScript served as `text/plain`; adding
Nginx MIME types fixed it. A second run found one test ambiguous after the
second demo location; that test now selects the original fixed demo. The final
public container run passed five workflows, and the separate local operator
container passed two workflows including rich fictional analytics. Both
profiles were stopped without deleting their named SQLite volumes. Missing
and corrupted temporary model mounts and absent SQLite each returned controlled
503 readiness. The public profile returned 403 for analytics and ingestion.

Full local backend pytest passed **373** with five warnings in 99.89 s;
frontend typecheck/lint/format, 41 unit tests and build passed; all six
original Chromium workflows passed. Cold cached-image Compose readiness was
6.408 s and warm restart readiness 3.891 s. See PHASE6C_REPORT and
PHASE6C_EVIDENCE for latency, memory, image sizes, screenshots and limitations.
No commit, push, public deployment, binary upload, protected outcome analysis,
model fitting or dataset change occurred.

## Phase 6D — portfolio release preparation (2026-12-15)

Starting HEAD `0382854` and worktree were clean. Prepared a recruiter-facing
README, four Mermaid architecture diagrams, six reviewed and losslessly
optimized screenshot copies, a direct-dependency license inventory, changelog
and release checklist. Images remain ignored and require approval before
staging; no project license was chosen.

Fresh no-cache local Linux Docker build passed the Python 3.12 hash-lock
installation and builder/runtime `pip check`. An isolated release-candidate
snapshot, without ignored models or research data, passed 365 artifact-free
backend tests (8 deselected, 5 warnings, 121.72 s), frontend `npm ci`,
typecheck, lint, format, 41 unit tests and production build. After verified
trusted provisioning, the snapshot passed all 373 backend tests (5 warnings,
116.74 s). Original local Chromium passed 6 workflows; public demo Compose
passed 5; separate operator Compose passed 2. The public profile showed
synthetic provenance, withheld inconsistent probabilities, and returned 403
for analytics and ingestion. Both Compose profiles were stopped with data
volumes preserved.

The frozen Phase 3D protocol, eight serving-file hashes and research dataset
logical digest matched; protected outcomes were not opened. Ruff lint/format,
`pip check`, frontend dependency tree, full `npm audit` (zero vulnerabilities)
and Git whitespace checks passed. The 292-file, 16-commit tracked history scan
found no high-confidence secret-pattern or generated sensitive filename match;
one older nonsecret user-specific path and non-no-reply author identity need
owner review. GitHub-hosted CI has not run. See PHASE6D_REPORT and
PHASE6D_EVIDENCE for exact scope, results and release blockers. No commit,
push, public deployment, license selection or binary upload occurred.

## Final release preparation follow-up (2026-12-15)

The owner confirmed rights to license QueueLess source and supplied the exact
`Copyright (c) 2026 Bhumika Gupta` notice. Added the standard MIT `LICENSE`,
Python and frontend package declarations, and documented attribution and the
separate model/dataset rights boundary. The six approved documentation PNGs
were visually reviewed again and had no PNG text metadata or visible private
information. `.gitignore` now exposes only those six images; none is staged.
All local README links and image references resolve.

The ignored eight-file serving archive, each pinned file, Phase 3D protocol
and frozen research dataset logical identity matched again. A tracked release
receipt records archive and file sizes/hashes for a possible future GitHub
Release asset, conditional on distribution-rights review and upload approval.
No model or dataset bytes changed or left the workspace. Reviewed the public
and manual trusted workflows: read-only permissions, pinned actions, main-only
trusted execution, offline preflight and no binary upload. Git history has one
author/committer identity across 16 commits; its personal email and an older
nonsecret local path require an owner disclosure decision before public push.
No history rewrite, commit, push, upload or deployment occurred.

After the release metadata edits, an initial sandboxed full pytest attempt
reported 299 passed and 74 setup errors because temporary-file creation was
denied; the authorized rerun passed all **373** tests with five warnings in
2023.92 s. A sandboxed Vitest attempt failed before collecting tests because
worker spawning was denied; the authorized rerun passed all **41** tests in
18.55 s. The first local wheel build was similarly blocked by pip temporary
directory permissions; the authorized rerun built a wheel carrying the MIT
metadata and LICENSE. The six local Chromium workflows passed again in 22.4 s. The seven
container workflows passed in Phase 6D before these documentation and package
metadata edits; no application source changed. Frontend typecheck, lint,
format and build, backend Ruff lint/format, `pip check`, dependency tree,
`npm audit` (zero vulnerabilities), README links, image metadata/hashes,
release receipt equality and local MIT wheel packaging passed. The wheel was
kept under ignored local artifacts. No frozen model or dataset bytes changed.

## 2026-12-15: Publication clone privacy sanitization (Prompt #044)

- Created fresh `QueueLess-public-final` with `git clone --no-local --no-tags --single-branch --branch main`; retained local `origin` for `git-filter-repo` freshness check. The first clone remains unchanged. `git-filter-repo` 2.47.0 from its verified official wheel completed without `--force`; it removed `origin` automatically. The new clone has 17 mapped commits, sanitized HEAD `590d17685d183a0dab9fa1834df25a868432f45c`, and no remote. Original HEAD remains `7f2de9c47de587aba73a666d309065e8dfc0808c`. Both pre-documentation HEAD trees equal `0f5fde4c85254579a2e1d175e28b7518eb3681c0`.
- Compared every mapped historical tree: only four old `frontend/README.md` snapshots changed. Commit names, timestamps and messages matched. Scanned 17 reachable commits and 445 unique blobs: no historical personal email, private path, other user-specific Windows path pattern or high-confidence credential pattern. `git fsck` found no unreachable objects. Raw inputs and commit-map remain private.
- Frozen pilot/research manifests and all five referenced files in each bundle matched stored hashes; all eight serving files, Phase 3D protocol, and tracked Phase 3A through 3D evidence matched. No protected outcomes were parsed. Added the revision bridge without modifying frozen receipts.
- Artifact-free backend: `365 passed, 8 deselected, 5 warnings`; trusted full backend after verified ignored serving bundle provisioning: `373 passed, 5 warnings`. Ruff lint/format and Git whitespace checks passed. Frontend typecheck, lint, format, 41 unit tests and production build passed.
- `npm ci --offline` failed because the lockfile's Zod tarball was not cached; registry `npm ci` then failed with `ECONNRESET`. For frontend verification, copied the existing installed `node_modules` from the original workspace into the ignored clone directory after confirming identical package-lock hashes. This is **not** a successful fresh npm install. No hosted CI run, commit, push or upload occurred.
- Remaining: review the final uncommitted diff and provenance bridge, repeat dependency install when registry is reliable, establish trusted artifact distribution rights/channel, run hosted CI after publication approval, and obtain explicit approval before any commit or public release.

## 2026-12-15: Final publication candidate verification (Prompt #045)

- Reviewed exactly five pending publication documentation files. The 17 public revision-map rows exactly match the private filter-repo commit-map. All 765 revision fields examined across research/configuration metadata contain 13 distinct original revisions, each uniquely mapped. No frozen evidence was edited. README has 34 resolvable local references, including all six tracked screenshots.
- Fresh `npm.cmd ci` succeeded using the unchanged committed lockfile and configured npm registry with bounded fetch retries: 160 packages installed, 167 audited, zero vulnerabilities reported. The earlier network failure remains in the historical Prompt #044 record. After this fresh install, frontend typecheck, lint, format, 41 unit tests (six files), and production build passed.
- Reconfirmed frozen pilot/research manifest and referenced file hashes, eight staged serving file hashes, Phase 3D protocol hash and unchanged tracked Phase 3A through 3D evidence. No protected outcomes were parsed. The publication history has one branch, no remote or alternate object store, no unreachable objects, no old private email/path, and no staged files. The trusted workflow is manual, restricted to `main` and the labeled trusted runner; branch protection and runner access controls still require configuration before hosted use.
- Remaining: final owner approval for the five-file provenance commit and any GitHub publication; model binary distribution rights and trusted delivery channel; GitHub-hosted CI execution; production security and real-world validation. No commit, push, upload or deployment was performed.

## 2026-12-16: Phase 7B cloud-compatible synthetic demo

Implemented the separate cloud factory, private verified provisioning, ephemeral fictional database, bounded resource controls, security headers, public operator isolation and Render Free blueprint. See [PHASE7B_REPORT.md](PHASE7B_REPORT.md) and [PHASE7B_EVIDENCE.json](PHASE7B_EVIDENCE.json) for actual outcomes and failure history. Backend: 394 artifact-free and 403 full tests passed; frontend: 42 passed; six original dev browser workflows and eight cloud workflows passed. Compose public checks had one timeout that passed a single unchanged rerun; two local operator checks passed. Docker smoke and frozen integrity checks passed. Phase 7C resource acceptance and hosted verification are unexecuted. No commit, push, upload or cloud deployment occurred.

### Phase 7C-C6A targeted cloud performance optimization

Async liveness, bounded fail-closed database readiness probing and two bounded probe admission slots were implemented sequentially. Short constrained profiles and focused regression are recorded in PHASE7C_CHECKPOINT.md and PHASE7C_EVIDENCE.json. Final short-profile health P95/max: 594/703 ms; readiness: 703/719 ms; peak memory: 404226048 bytes; zero OOMs/restarts. Trusted synthetic model/guard and operator-isolation smoke passed. The earlier sustained responsiveness failure remains unresolved; C6B must repeat uninterrupted acceptance. No commit, push, upload or deployment.

### Phase 7C-C6B1 full deployment image verification

The complete cloud Dockerfile built as queueless-cloud:phase7c-c6b1 (sha256:8c7271483044753057e2526f1c197d7fc670195672d51ef53a4d699df1f8de29). Constrained local startup, trusted provisioning, dynamic port, non-root execution, synthetic prediction parity, probability guard, operator isolation and fail-closed readiness passed. Missing/corrupt bundle cases exited nonzero. Receipt: PHASE7C_C6B1_VERIFICATION.json. C6B2 sustained acceptance is outstanding; no commit, push, upload or deployment.

### Phase 7C-C6B2 sustained revalidation

The corrected 900-second local benchmark on the exact C6B1 deployment image completed a valid 909.359-second traffic window with no pause flags, 1043 scheduled = 826 completed + 217 skipped and zero outstanding. Memory/OOM/restart criteria passed, but health P95/max were 4840/18109 ms and readiness P95/max 4715/18109 ms, with 3 health and 2 readiness timeouts and 57 readiness 503s. Phase 7C-D remains NO-GO. Raw and summarized receipts are preserved in artifacts/cloud/phase7c_c6b2.json and PHASE7C_EVIDENCE.json. No application or scientific changes, commit, push, upload or deployment.

### Phase 7C-H hosting feasibility reassessment

Local 180-second mixed profiles on the exact C6B1 image at 0.25, 0.5 and 1.0 CPU all met the existing short-profile health/readiness targets with zero timeouts and no pause/OOM/restart flags. Lowest tested passing CPU: 0.25, without a 15-minute or hosted guarantee. Render and Koyeb Free publish 0.1 CPU, matching the prior failed CPU class. At a strict zero budget, public full-stack deployment remains NO-GO. See PHASE7C_CHECKPOINT.md and PHASE7C_EVIDENCE.json for measured results and provider sources. No application, model or research changes.

### Phase 8A — static portfolio strategy audit

The owner deferred full-stack cloud hosting and authorized a read-only feasibility audit of a free interactive static portfolio. `PHASE8A_REPORT.md` and `PHASE8A_EVIDENCE.json` record route and API dependencies, the seven-family explorer design, an offline frozen-model output plan, GitHub Pages path and routing requirements, and publication rights and security gates. **GO for Phase 8B implementation; NO-GO for publication until precomputed-output rights and static-build verification are approved.** No application changes, model runs, protected outcome access, commit, upload or deployment occurred. Prior Phase 7 failures remain preserved.

### Phase 8B1 — private static prediction fixtures

Implemented `tools/generate_portfolio_fixtures.py` and four focused tests. Seven fictional states cover all scenario families and are staged under ignored `artifacts/portfolio/phase8b1/`; no simulator observations or protected outcomes were used. The generator verified frozen model/protocol identities and reused the prediction service and probability guard. One output has probabilities available and six have them withheld as `standalone_point_incompatible`. Canonical fixture SHA-256: `054a9a89366ebdedeb24ef5f9869e2884baf1d2205ea3648054fa6d90c120135`. Byte-exact repeat generation, API parity for available/withheld cases, the eight-file serving archive check, Ruff lint/format, and `git diff --check` passed; focused pytest: **4 passed, 1 existing deprecation warning**. See `PHASE8B1_REPORT.md` and `PHASE8B1_EVIDENCE.json`. No frontend change, commit, upload or deployment. **GO for 8B2 implementation; NO-GO for public fixture release pending owner output-rights approval.**

### Phase 8B2 — interactive static portfolio frontend

Added a separate React/Vite portfolio entry, seven-state explorer, hash-validated read-only fixture adapter and GitHub Pages `/QueueLess/` base with hash routing. The normal full-stack entry and API behavior remain separate. Static output is isolated under ignored `artifacts/portfolio/site/`, and the copied fixture matches the approved Phase 8B1 SHA-256. The owner confirmed the canonical repository URL; the research report and local Docker guide targets exist on `main`. Typecheck, Biome lint/format, **49 frontend unit tests**, **2 portfolio Chromium workflows**, **6 existing full-stack Chromium workflows**, both production builds and Git whitespace check passed. The first full-stack browser attempt failed because this publication clone lacks `.venv`; the unchanged suite passed with the existing interpreter and clone `PYTHONPATH`. The first static build missed Tailwind classes and was corrected; the superseded output under `frontend/dist/portfolio` was removed. See `PHASE8B2_REPORT.md` and `PHASE8B2_EVIDENCE.json`. **GO for 8B3 verification; NO-GO for publication without output-rights approval and final release checks.** No commit, push, upload or deployment.

### Phase 8B3 — static portfolio build and integration verification

Fresh `npm.cmd ci` from the committed lock installed 160 packages and reported zero vulnerabilities. The local `/QueueLess/` production preview passed **4 portfolio Chromium workflows**, covering seven exact fixture displays, one available/six withheld probability examples, hash-route navigation, research charts, links, three viewport widths, keyboard focus and static-only requests. The copied fixture retained SHA-256 `054a9a89366ebdedeb24ef5f9869e2884baf1d2205ea3648054fa6d90c120135`. Frontend typecheck, lint, format, **49 unit tests**, both production builds and **6 existing full-stack Chromium workflows** passed. Focused Python fixture parity rerun: **4 passed, 1 warning**, after correcting `PYTHONPATH` to resolve the publication clone instead of the shared environment's editable installation. The eight serving files and trusted archive verified; tracked Phase 3 evidence and protocol match `HEAD`. Research dataset files are absent here, so their bytes were not rehashed. Six screenshots, the static build and fixture remain ignored. See `PHASE8B3_REPORT.md` and `PHASE8B3_EVIDENCE.json`. **GO for 8C acceptance review; NO-GO for publication pending owner authorization of model-derived outputs and final asset/notices review.** No commit, upload or deployment.

Research control follow-up: The “Explore measured results” fragment link changed the `HashRouter` route in the static preview instead of scrolling. Replaced it with a keyboard-operable button that focuses and scrolls to the results section, respecting reduced-motion preference. The rebuilt portfolio passed **5 Chromium workflows**, including a new click/Enter/viewport/route regression. The focused full-stack Research browser workflow, **49 frontend unit tests**, typecheck, lint, format, both builds and Git whitespace check passed. Fixture SHA-256 and frozen research evidence remained unchanged. See the follow-up section and additive receipt in the Phase 8B3 report/evidence. No commit, upload or deployment.

### Phase 8C — final static publication acceptance audit

Reviewed Phase 8A–8B3 evidence, source MIT scope, the 211-entry frontend lock license inventory, the corrected local production site, repository history, current source and static assets. Both original private synthetic dataset manifests matched their receipts, and all ten referenced files matched hashes and byte sizes; no protected outcome content was inspected. Eight serving files, the portfolio fixture, frozen Phase 3 evidence/protocol and 17-entry revision map verified. Root README: 34 local links checked, none missing. A manual SHA-pinned Pages workflow was prepared with main/owner-variable/exact-fixture/tracked-notice gates and no PR trigger; it has not run. The current committed HEAD lacks the static entry and build script, while the exact fixture and notice file remain untracked/absent, so a clean checkout cannot yet build the portfolio. The configured GitHub origin and existing uncommitted Phase 7/8 changes require exact staging review. See `PHASE8C_REPORT.md`, `PHASE8C_EVIDENCE.json` and `PORTFOLIO_RELEASE_CHECKLIST.md`. **GO for preparation, NO-GO for public publication** pending explicit output rights, notices, clean-checkout verification, protection settings and deployment approval. No commit, push, upload, visibility change or deployment.

### Phase 8C1 - authorized publication materials

Recorded the owner's conditional public-distribution authorization and its exclusions. Copied the seven-example fixture byte-for-byte into the proposed publication path; SHA-256 remains `054a9a89366ebdedeb24ef5f9869e2884baf1d2205ea3648054fa6d90c120135`. Completed a 29-package bundled JavaScript license inventory and added verified notices for five build tools. Updated README to separate the static portfolio, local full-stack demo, frozen synthetic research and deferred full-stack cloud hosting. Visually reviewed six ignored screenshots. An isolated source snapshot with only the approved fixture passed `npm.cmd ci` (160 packages, zero reported vulnerabilities) and the production portfolio build. Typecheck, lint, format, 49 frontend unit tests, five portfolio Chromium workflows, local asset screening, 39 README links and `git diff --check` passed. Initial Vitest sandbox EPERM and occupied preview port were resolved by permitted reruns; neither was a test assertion failure. No backend or frozen research sweep was repeated. See `PHASE8C1_REPORT.md` and `PHASE8C1_EVIDENCE.json`. **GO for Phase 8C2 review; NO-GO for publication** until exact staging, notice approval, committed-checkout verification and separate deployment authorization. No staging, commit, push, upload, visibility change or deployment.

### Phase 8C2 - exact pre-staging publication review

Reviewed every changed/untracked text file and tracked diff, all three workflows, 12 existing/new screenshots, the approved fixture, bundled license notices, frozen research evidence and eight serving hashes. The 71-path working-tree inventory is classified in PUBLICATION_FILE_MANIFEST.md: 42 INCLUDE, 15 EXCLUDE and 14 OWNER REVIEW; 16 modified, 55 untracked, zero deleted or staged. The Pages workflow now pins the exact third-party notice SHA-256 as well as the fixture SHA-256; three Bash run blocks passed syntax checks, and all 11 action uses are immutable 40-hex pins. The already tracked manual trusted workflow still targets an unprotected self-hosted runner and must be removed or archived non-executably before public visibility. Mixed frontend config hunks and the API source hash in the private fixture receipt need owner decisions before selective staging. Eight serving files, the Phase 3D protocol, frozen Phase 3 evidence, 17-entry revision map and portfolio fixture verified. The existing 0.1-vCPU failed evidence remains intact; README links the latest checkpoint rather than the earlier stale resource summary. No protected outcomes were read. See PHASE8C2_REPORT.md and PHASE8C2_EVIDENCE.json. NO-GO for publication staging pending listed decisions. No staging, commit, push, upload or deployment.

### Phase 8C3 — selective staging and staged-index verification

The owner approved the static publication subset, six screenshots, verified API source/test, historical failed cloud evidence and non-executable archival of the trusted workflow. Staged static-only hunks of mixed frontend configuration; cloud-specific hunks and deferred Render work remain unstaged. The trusted workflow was archived byte-for-byte. The third-party notice hash matched the Pages gate; 35 email occurrences, 22 unique addresses and 34 matching lines are legitimate upstream Vite attribution. The earlier 15 was a narrow provider-only count. Six screenshot hashes and dimensions verified.

An ignored Git-index export passed `npm.cmd ci` (160 packages, zero reported vulnerabilities), frontend typecheck/lint/format, **48 unit tests**, normal and portfolio builds, and **5 static Chromium workflows**. Backend snapshot: **369 artifact-free passed, 11 deselected; 380 trusted passed**, each with 5 warnings. Ordinary publication worktree: **416 backend passed** and **6 full-stack Chromium workflows passed**. Ruff lint/format, local README links and static output screening passed. Initial snapshot runs exposed two missing test prerequisites: the archived-workflow test needed its approved assertion updated, and trusted replay needed its ignored receipt copied locally; both were corrected and rerun. The Pages workflow format command was corrected to omit a deferred cloud-only file. Twelve whitespace-only lines in the Phase 7C JSON were normalized (24 bytes removed); parsed evidence values stayed identical, and staged Git whitespace check passed.

The fixture, all eight serving artifact hashes, Phase 3D protocol and frozen Phase 3 evidence/revision map remain intact. No protected outcome was opened, and no scientific result was changed. See `PHASE8C3_REPORT.md`, `PHASE8C3_EVIDENCE.json` and `PUBLICATION_FILE_MANIFEST.md` for the staged and unstaged inventories. **GO for Phase 8C4 final review; NO-GO for publication** pending separate commit, repository-protection, visibility and deployment decisions. No commit, push, upload or deployment occurred.
