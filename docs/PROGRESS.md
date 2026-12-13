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
