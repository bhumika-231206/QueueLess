# Versioned dataset pipeline

Phase 1C implements the approved pilot and research_v1 generation. All generated
rows are synthetic.

## Modules and execution

| Module in `queueless.data` | Responsibility |
| --- | --- |
| configuration | Strict frozen generation config, behavioral identity, split constraints |
| generation | Sequential independent runs, observation-only retention, staged publication |
| serialization | Canonical JSON, strict typed decoding, SHA-256 |
| csv_io / parquet_io | Explicit schema export/import, UTC and null preservation |
| splits | Validate fixed run schedule and independent arrival/service stream seeds |
| manifests | File checksums, source/environment inventories, logical identity |
| bundle | Full cross-format, cross-record, provenance and conservation validation |
| quality | Structural counts, missingness and target availability by group |
| ingestion | Privacy-minimizing real CSV adapter and collection-session metadata |
| __main__ | Generate, validate, inspect and quality commands |

The existing QueueObservation, SimulationScenario, SimulationRunMetadata and
DatasetProvenance remain authoritative. No duplicate observation model is introduced.
The engine depends on `data.validation`, not generation; only data orchestration
imports the engine. Domain validation and feature extraction remain independent of
PyArrow, SimPy and any API or frontend.

Generation refuses existing destinations, accepts only the exact approved research_v1
configuration for research generation, and bounds pilots
to 40 runs and 5,000 expected observations. A Poisson count is random, so this is
an expected-count budget rather than an exact row cap. Failures remove the staging
directory; successful validation precedes publication by directory rename. There is
no resume, append, overwrite or multiprocessing mode. Generation retains observations
but not event traces; each run still holds customer state for exact simulator metrics.

## Formats and compatibility

CSV is UTF-8 with LF records, a fixed ordered header and empty cells for None.
UTC timestamps use `YYYY-MM-DDTHH:MM:SS.ffffffZ`; integers reject decimal notation,
booleans and noncanonical leading zeros. No automatic timezone conversion, inference,
missing-target imputation or invalid-row repair is performed. Required empty cells fail.

Parquet uses explicit nullable fields, int64 counters, strings for validated enums,
UTC microsecond timestamps, Zstandard compression and schema metadata. Python reads
UTC timestamps from integer microseconds, avoiding a Windows timezone-database
dependency. PyArrow is justified by typed storage and direct batch I/O; pandas is
unnecessary. Small pilot files include row-group overhead and need not achieve the
same compression ratio as larger research files.

Observation, generation config, manifest and quality versions start at 1.0.0.
Behavioral signatures use queueless-design-v1; logical identity uses
queueless-dataset-logical-v1. Existing scenario fingerprints retain their original
format. Unsupported versions and unknown/missing fields are rejected. Future changes
require explicit migrations, immutable original bundles and compatibility tests.

## Diversity and fixed schedules

Seven families: quiet afternoon, normal weekday, lunch rush, understaffing, counter
breakdown, arrival burst and weekend. Each lasts four hours, starts empty, uses zero
warm-up and stop-and-censor closing. These are transient operational scenarios, not
stationary benchmark samples. Three counters are configured; staffing/outages control
operational counts. Arrival rates range from 15 to 120/hour.

| Variant | Distribution | Mean seconds | CV | Arrival multiplier |
| --- | --- | ---: | ---: | ---: |
| A | Exponential | 180 | 1 | 1.0 |
| B | Deterministic | 120 | 0 | 0.8 |
| C (research only) | Lognormal | 150 | 0.3 | 0.9 |
| D (research only) | Exponential | 240 | 1 | 1.1 |
| H (held out) | Lognormal | 240 | 1 | 1.2 |

Rates are clipped to the declared range; burst timing/duration and outage schedules
also vary explicitly. C reduces operational staffing. Resolved JSON files contain
every parameter, including all counter service distributions. `tools/create_dataset_configs.py`
recreates only configurations and the empty template, never observations. The compact
design changes multiple factors together; it is not a factorial causal experiment.

Pilot: 21 configurations, 28 runs; A has one training and one validation replication,
B one training replication, H one test replication per family (14/7/7 runs). Its test
is a held-out-configuration test, not an additional ID test. Master seed 2026121401.

Proposed research: 35 configurations, 700 runs; training 420, validation 70, ID test
70, OOD test 140 (60/10/10/20 percent of runs). A-D appear in training and independent
validation/ID runs; H appears only in OOD. Master seed 2026121402. Expected count is
97,105, not a guaranteed 100,000. Full research_v1 generation was authorized and completed; other research schedules
require separate review.

Each schedule has globally unique replication indices, avoiding reused streams across
configurations. Existing SeedSequence derivation provides separate arrival/service
seeds; validation checks derivation and global seed uniqueness. Split assignments
are declared before outcomes, with no row randomization or balancing by target.
Behavioral signatures strip descriptive scenario/location/counter labels but retain
counter order and actual parameters. Renaming an identical configuration cannot
place it on both sides of a held-out boundary. This detects exact equivalence, not
every mathematically equivalent or nearly identical scenario.

## Manifest and integrity

Every bundle contains observations.csv, observations.parquet, splits.csv, quality.json,
quality.md, manifest.json and manifest.sha256. The manifest embeds complete generation
configurations, original fingerprints, behavioral signatures, every run and seed,
engine version, source Git revision/dirty flag, actual source-file SHA-256 inventory,
dependency/Python/platform inventory, lock hash, row counts and file hashes/sizes.
Seeds can exceed 64 bits: JSON consumers must preserve arbitrary-precision integers.

Logical identity includes canonical configuration and observation hashes, fingerprints,
source digest, dependency versions and lock digest. Wall-clock creation/execution
timestamps, timing/memory measurements and dirty status do not define deterministic
content. Source inventory covers `src/**/*.py` and pyproject.toml; resolved configs
are separately embedded. It is not a snapshot of docs or the whole Git working tree.

Validation checks all file references/checksums, strict contracts, duplicate IDs,
timestamp ordering, counter capacity, per-run customer conservation, run metadata,
split/stream isolation, CSV-Parquet row equality and recomputed quality/logical digests.
Checksums detect accidental corruption, not authenticity against malicious replacement
of both data and hashes. `inspect` checks artifact integrity; `validate` and `quality`
also perform complete semantic validation. No event trace is needed for this layer;
dynamic event invariants remain the simulator's responsibility.

## Resource measurements

Generation records simulation, CSV/Parquet writing, import/domain validation, artifact
checksum and final integrity-validation times. Total includes instrumentation, source
inventory and manifest work up to the final manifest rewrite/rename, excluding those
last small publication operations and CLI startup. Checksum time covers five artifacts,
not all incidental source/manifest hashing. Timings are not expected to sum to total.
tracemalloc peak measures Python-managed allocations; Arrow pool peak is process-lifetime
native pool allocation. Neither is total RSS, and they must not be added as a complete
memory estimate. Validation holds one run plus a dataset-wide ID set, so memory is
not constant in dataset size. See PILOT_DATASET_REPORT for actual results and estimates.
