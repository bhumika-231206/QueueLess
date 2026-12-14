# QueueLess synthetic pilot dataset card

Dataset: queueless-pilot-v1. Observation and manifest schema: 1.0.0.
This dataset is entirely synthetic and does not represent measured cafeteria behavior.

Purpose: verify a reproducible data foundation for future queue research and ML.
Intended uses are pipeline testing and, after separate authorization, exploratory
research and comparison of methods under declared simulation assumptions. It cannot
establish real-world predictive accuracy, staffing effectiveness or production safety.

QueueSim generates independent piecewise-Poisson arrival streams with shared FIFO,
three configured counters, exponential/deterministic/lognormal service, scheduled
non-preemptive outages, and explicit closing censoring. All seven scenario families
appear with three behaviorally distinct configurations each. A fixed schedule has
28 runs, 21 configurations and 3,864 expected arrivals. Actual composition, performance,
missingness and validation are in [PILOT_DATASET_REPORT](PILOT_DATASET_REPORT.md).

The 16-column observation contract preserves UTC timestamps, source, status, schema,
anonymous event/location IDs and scenario/run references. Derived waiting and service
durations remain computed from timestamps. CSV and typed Parquet contain the same
records; manifests preserve full configurations, source digest, exact environment,
seed streams and file checksums. See [DATA_DICTIONARY](DATA_DICTIONARY.md).

Splits are fixed by independent run: 14 train, 7 validation and 7 held-out-configuration
test runs. Whole runs never cross partitions. Training/validation share A behavior
with independent streams; H behavior appears only in test. This pilot does not have
a separate ID test partition. The subsequent research release uses four partitions with 60/10/10/20
percent of runs; see the full release section below. See [DATASET_PIPELINE](DATASET_PIPELINE.md).

Missing targets are not imputed and incomplete rows are not removed. Known waits
include customers still in service. Right-censored waits mean still waiting at a
confirmed cutoff. Abandonment and unknown outcomes remain separate; this engine
does not simulate abandonment. Known-wait counts overlap completed/in-service counts
and must not be added to them as disjoint outcome totals.

Potential biases: empty initial state and four-hour windows; independent Poisson
arrivals, FIFO and independent service assumptions; no group arrivals, abandonment,
finite queue capacity, heterogeneous customer behavior or empirical calibration.
Held-out H changes several parameters jointly and has longer, variable service;
generalization differences cannot be attributed to a single factor. Few pilot runs
per configuration cannot support precise performance uncertainty. Real staffing,
arrival dependence, service variability and observation error may differ substantially.

Appropriate future features must use the existing arrival allowlist. IDs, seeds,
scenario labels and fingerprints are provenance/grouping only. Post-service times
and future realized state must never enter earlier predictions. No transforms or
models have been fitted in this phase.

Reproduce using the Windows/Python 3.12 hashed lock, the recorded source inventory
and `configs/datasets/pilot_v1.json`; generate into a new destination using the README
command. Creation timestamps/timings differ; compare logical digest and deterministic
artifact hashes. Reproducibility has been checked only in this local pinned environment.
The source working tree is recorded as dirty because no commit was authorized.

There are no real people or personal identifiers in the synthetic data. Future campus
collection requires permission, minimization and access/retention controls as described
in [DATA_COLLECTION_GUIDE](DATA_COLLECTION_GUIDE.md). Dataset files are ignored by Git;
documentation stores structural summaries only. No license for third-party real data
or permission to collect it is implied.

## Full research_v1 release

The approved full synthetic dataset was generated on 2026-12-14: 97,238 actual
observations versus 97,105 expected, across 700 independent runs and 35 configurations.
Run partitions are 420 training, 70 validation, 70 ID test and 140 OOD test. This
release remains synthetic and has no measured cafeteria accuracy. The frozen checksums,
structural composition, missingness, resource measurements and reproduction procedure
are in [RESEARCH_DATASET_REPORT](RESEARCH_DATASET_REPORT.md) and
[RESEARCH_DATASET_EVIDENCE](RESEARCH_DATASET_EVIDENCE.json).

Test partitions are reserved for final evaluation. Their target counts document
structural availability only; do not use their outcomes for model or feature choices.
Future changes require a new version and must preserve the v1 bundle.

Phase 2 training-only scientific findings are in EDA_RESEARCH_REPORT.md. Original
generation metadata and dataset hashes remain unchanged; analysis has a separate lock
and source digest. No fitted models or real-world accuracy claims follow from EDA.
