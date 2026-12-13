# QueueLess data dictionary

## Status and schema version

Phase 1A established typed in-memory contracts and validation. Phase 1B QueueSim now
produces validated observations in memory for bounded demonstrations and scientific
checks. Phase 1C exports the approved synthetic pilot with strict CSV/Parquet
round trips. No full research dataset or real observations are collected. Handwritten
fixtures remain contract examples, distinct from measured simulation results.

Initial observation schema: **1.0.0**, exported as `OBSERVATION_SCHEMA_VERSION`.
Observations, run manifests, and dataset provenance must declare this supported
version. Dataset validation rejects mixed sources and mismatched/unsupported schema
versions. A dataset can contain multiple declared simulation runs.

Versioning policy: breaking field, unit, meaning, or requiredness changes increment
the major version; compatible optional additions increment minor; documentation or
validation corrections that preserve meaning increment patch. Even minor versions
require an explicitly updated reader and compatibility tests: no automatic acceptance
by matching only the major version. Future migrations must be explicit, tested,
retain original provenance/version, and record transformations. Never reinterpret
old datasets silently. Observation schema, package version, and fingerprint format
are separate versioned concepts. No file loader or migration engine exists yet.

## Construction and validation

Frozen, keyword-only standard-library dataclasses provide readable, immutable
contracts without new dependencies. Nested collections use tuples; enums must be
actual enum values, not unparsed strings. Validation runs during construction.
Missing required constructor arguments raise `TypeError`; invalid provided values
raise `ContractError` (a `ValueError`). No input is repaired or coerced.

`validate_dataset` checks tuple collections, duplicate identifiers, references,
source/schema agreement, capacity bounds, simulation horizons, configuration hashes,
replication/seed reuse, and provenance timing. Call it before downstream processing:
object construction alone cannot check contextual constraints. Empty observations
are valid, including a zero-arrival run; the complete run manifest must still match
the provenance run IDs. Extra declared runs need not have observations. An empty
real dataset has no run manifest. IDs are unique within the validation scope; future
dataset merging must check IDs again rather than assuming global uniqueness.

## Time and units

- Event times are aware Python datetimes with UTC offset zero. Naive and nonzero
  offsets are rejected; future adapters must convert explicitly before construction.
- Future interchange timestamps should be ISO 8601 UTC, e.g. `2026-01-01T12:00:00Z`.
- Simulation offsets, service configuration means, warm-up, and drain limits use
  **seconds**. Arrival intensity uses **arrivals per minute**.
- Derived observation durations use floating-point **minutes**, without rounding.
- Location `timezone_label` is a nonblank presentation/provenance label, conventionally
  an IANA name such as `Asia/Kolkata`. Phase 1A does not validate it against a timezone
  database or perform conversions; Windows timezone data is not added as a dependency.
- Events satisfy arrival <= service start <= service end <= observation cutoff when
  present. Abandonment must fall between arrival and cutoff and excludes service.
- Zero wait is valid. Equal service timestamps are accepted for limited-resolution
  observations; future simulated service draws must be strictly positive. Future
  collection metadata must state actual timestamp resolution and measurement error.

## Observation fields

| Field | Type | Requiredness and meaning | Research role |
| --- | --- | --- | --- |
| schema_version | str | Defaults to 1.0.0; other versions rejected | Provenance |
| observation_id | str | Required nonblank event ID; not a customer identity | Audit only |
| location_id | str | Required configured location reference | Context/grouping |
| arrival_time | datetime | Required UTC arrival instant | Current-arrival input |
| service_start_time | datetime or None | Known service start, otherwise None | Outcome/target endpoint |
| service_end_time | datetime or None | Known completion; requires start | Post-outcome |
| abandonment_time | datetime or None | Known queue exit before service; abandoned status only | Competing outcome |
| observation_end_time | datetime | Required last cutoff through which the state is known | Follow-up/censoring |
| queue_length_at_arrival | int or None | Waiting customers immediately before this arrival; excludes people in service | Current-arrival input |
| active_counters | int or None | Operational counters, both busy and idle | Current-arrival input |
| busy_counters_at_arrival | int or None | Optional operational counters currently serving; requires known active count | Current-arrival input |
| source_type | SourceType | SYNTHETIC or REAL | Provenance only |
| scenario_id | str or None | Required synthetic; forbidden real | Grouping/provenance |
| run_id | str or None | Required synthetic; forbidden real | Grouping/provenance |
| outcome_status | OutcomeStatus | Required consistent state from table below | Outcome only |
| incomplete_reason | IncompleteReason or None | Required for incomplete states; forbidden completed/abandoned | Outcome quality |

Queue length and active count are required constructor fields but may explicitly be
None for real observations when unmeasured. Both must be known for synthetic records.
Busy count is optional for either source. None means unknown, never zero. Counts
reject booleans, fractional values, negatives, NaN, and infinity.

## Outcomes and derived quantities

| Status | Required timestamps/state | Duration semantics |
| --- | --- | --- |
| COMPLETED | Start and end; no abandonment or incomplete reason | Waiting and service durations known |
| IN_SERVICE | Start, no end; CLOSING or OBSERVATION_CUTOFF reason | Waiting duration known; service duration right-censored |
| WAITING | Neither start nor end; confirmed waiting at cutoff; CLOSING or OBSERVATION_CUTOFF | Waiting duration right-censored |
| ABANDONED | Abandonment time; no start/end or incomplete reason | Known time until abandonment; not time until service |
| UNKNOWN | No end/abandonment; start may be known; LOST_OBSERVATION or UNMEASURED | No censoring claim without confirmed state |

`waiting_time_minutes` is `(service_start_time - arrival_time) / 60 seconds`, or None
without start. A known start supplies a completed wait even when the later service
outcome is unknown. `service_duration_minutes` requires start and end.
`waiting_lower_bound_minutes` is cutoff minus arrival only for WAITING records.
`abandonment_duration_minutes` is abandonment minus arrival only for ABANDONED records.
Abandonment duration is never returned as a waiting-time target or censoring bound.

An end without a measured start is rejected in schema 1.0.0. A future ingestion
workflow must preserve such partial source evidence separately or introduce an
explicit schema extension; it must not invent a start or silently discard evidence.

Missing start time alone does not establish censoring. Waiting/in-service statuses
certify continuous follow-up to cutoff; UNKNOWN does not. Treat abandonment as a
competing event, not automatically as independent censoring for a latent service
wait. Completed-only analyses can systematically understate long waits. Future
survival/competing-risk analysis must state its estimand and assumptions.

## Counter semantics

| Quantity | Definition |
| --- | --- |
| Configured | Physical service counters in QueueLocationConfig; at least one |
| Operational / active | Counters capable of serving, busy or idle; may be zero |
| Busy | Operational counters serving a customer at the measurement instant |
| Idle | Operational minus busy, only if both are known |
| Unavailable | Configured minus operational, only if operational is known |

Object validation enforces 0 <= busy <= operational. Collection validation enforces
operational <= configured. `idle_counters_at_arrival` returns None when either
component is unknown. Configured capacity is contextual, not duplicated in each row.
The Phase 1B simulator uses non-preemptive withdrawal: a busy counter remains
operational/busy until its current service finishes, then becomes unavailable.
Requested outage schedules alone therefore cannot establish the actual busy count
or exact operational count at every instant. Domain validation does not reconstruct
event state from completed observations. QueueSim independently checks these dynamics
at each event and retains actual arrival-state measurements.

## Configuration and provenance contracts

| Contract | Fields and constraints |
| --- | --- |
| ServiceTimeConfig | distribution; positive finite mean_seconds; positive coefficient_of_variation only for lognormal |
| ServiceCounterConfig | Unique counter_id within location; service_time; boolean initially_operational |
| QueueLocationConfig | location_id; timezone_label; nonempty tuple of counters; FIFO only |
| ArrivalRateSegment | start/end seconds; end > start; finite nonnegative arrivals_per_minute |
| CounterAvailabilityEvent | at_seconds; known counter_id; boolean operational request |
| SimulationScenario | scenario_id, kind, location, positive duration_seconds, full contiguous ordered arrival_segments, warmup_seconds < duration, closing_policy, max_drain_seconds, ordered availability_events |
| SeedStream | Name and integer seed in [0, 2^128); distinct names/seeds within run |
| SoftwareVersion | Nonblank package/tool name and version; unique names in a manifest |
| SimulationRunMetadata | run/scenario/location IDs, replication_index, simulated start/end, executed_at, master_seed, streams, configuration_fingerprint, code_revision, code_dirty, python_version, software_versions, seed_strategy, schema_version |
| DatasetProvenance | dataset_id, source_type, created_at, method, privacy_note, run_ids, schema_version |

Synthetic run manifests require arrivals/service seed streams; additional named
streams are permitted. Replication indices are nonnegative; master seeds use the same
128-bit range. Within a scenario, repeated replication keys (master seed, index) and
reused stream seeds across runs (including renamed streams) are rejected. Across scenarios, intentionally
paired common random numbers may be used and must be reported as paired, not independent.
Metadata records a seed strategy but does not execute or prove its derivation.

All scenario fields, including nested counter settings and identifiers, participate
in `configuration_fingerprint()`. Canonical JSON sorts keys, uses compact separators
and UTF-8, preserves sequence order, normalizes integral floats to integers, rejects
nonfinite configuration values, and includes `queueless-config-v1` as its format tag.
SHA-256 produces a lowercase 64-character digest. Counter order is meaningful for
future tie-breaking; it is not sorted away. Python's built-in hash() is never used
for persistent fingerprints. The fingerprint identifies configuration, not a dataset
content checksum, proof of execution, or code version. Future semantic changes to
canonicalization require a new fingerprint format and compatibility tests.

The dataset creation instant must not precede real observation cutoffs or simulated
run execution times. Simulated calendar time is independent of wall-clock execution
time and may be in the future. CENSOR runs end exactly at closing; DRAIN runs end
between closing and closing plus their declared maximum drain. Synthetic arrivals
must be within [run start, closing), and record cutoffs cannot exceed run end.

## Prediction-time availability and horizons

| Prediction task | Origin and target | Permissible arrival-state inputs |
| --- | --- | --- |
| Current arrival | Predict at t for an arrival at t | Measured and available queue/counter state at t |
| 15-minute forecast | Predict at t for arrival at t + 15 minutes | History available by t; known plans or separately forecast state |
| 30-minute forecast | Predict at t for arrival at t + 30 minutes | Same availability rule |
| 60-minute forecast | Predict at t for arrival at t + 60 minutes | Same availability rule |

`extract_arrival_features(observation, prediction_time=...)` requires prediction_time
equal to arrival_time. It returns only arrival_time, queue_length_at_arrival,
active_counters, and busy_counters_at_arrival in an immutable ArrivalFeatures object.
It excludes service/abandonment timestamps, durations, outcome status, observation
cutoff, source type, run/scenario IDs, seeds, and simulator parameters.

Callers must certify that these measurements were actually available at arrival;
the contract cannot prove real-world collection latency or detect a falsely labeled
retrospective count. A future ingestion/forecast contract must include measurement
availability timestamps and point-in-time joins. No generic automatic conversion of
all observation fields into predictors is supported. Historical aggregates may use
only outcomes already known at the forecast origin. Future observed queue lengths,
actual future outages, and sampled future service durations are prohibited earlier
inputs. Known staffing plans are distinct from realized future availability.

## Privacy and scientific limits

Observation IDs identify anonymous events, never persistent people. No names, phone
numbers, faces, device identifiers, or personal profiles are required. Free-text
metadata is not an automatic PII detector: callers must keep it non-identifying.
Before a campus pilot, assess exact timestamp re-identification risk, minimize
precision, agree on operator permission, access controls, and retention, and document
measurement uncertainty. No real observations are collected in Phase 1A.

Synthetic data tests behavior under selected assumptions. It cannot establish
accuracy under actual cafeteria demand, customer behavior, measurement error, or
operational variation. Keep simulated and future held-out real-world performance
separate, with uncertainty and limitations disclosed.

## Phase 1B outputs and metrics

Observation schema remains 1.0.0. Raw engine offsets are floating-point seconds;
timestamp export floors offsets to microseconds, preserving ordering. Extremely short
positive services can therefore have equal exported start/end timestamps; raw event
time and metric duration remain positive. Closing, warm-up, and maximum-drain bounds
must be representable in microseconds; the engine rejects incompatible bounds instead
of silently changing configuration. Date overflow is not silently repaired.

SimulationResult contains existing observation/run/provenance contracts, a tuple of
SimulationEvent records, metrics, and a summary_only flag. Events contain elapsed
seconds, kind, anonymous customer admission index, optional counter ID, queue length,
busy count, and operational count. Intermediate arrival events may show an enqueued
customer before immediate dispatch; maximum queue metrics use settled dispatch state
and exclude that artificial immediate-service spike.

The measurement arrival cohort is [warmup, closing), followed to run end. Whole-run
total/completed/unfinished counts include warm-up arrivals; cohort counts are separate.
Completed means service ended; unfinished includes waiting and in-service customers.
Known-wait count includes customers who started service even if service is unfinished.
Mean/median/p90/p95 wait use those known waits only, with censored-wait count alongside.
Quantiles use NumPy's explicit linear interpolation. Empty samples yield None.

Time-window metrics use [warmup, closing), excluding drain. Average queue length is
the integrated waiting population divided by window seconds; the maximum uses actual
waiting state. Operational utilization is busy counter-seconds / operational
counter-seconds (None for zero denominator). Configured utilization uses configured
counter-seconds. Throughput counts completions in the same half-open window per hour,
including completions of warm-up arrivals but excluding completions exactly at closing.
These denominator choices must not be mixed with cohort completion fractions.

Little's-law diagnostics use the cohort arrival rate per second and known cohort
mean wait converted to seconds. When all cohort waits are known, carry-in waiting
exposure minus cohort waiting after closing gives the finite-window correction.
The correction/residual is unavailable when cohort waiting targets remain censored.
An empty cohort has no mean wait, although its zero total waiting contribution and
carry-in correction can still be evaluated. No exact finite-window uncorrected
equality or real-world accuracy is claimed.

## Phase 1C persistence and feature boundaries

CSV and Parquet persist the existing 16 observation fields without adding derived
target columns. CSV UTC timestamps have six fractional digits and a Z suffix; empty
optional cells are None. Parquet uses UTC microsecond timestamps, nullable int64
counts, validated enum strings and explicit schema metadata. Bundle/config versions
are independent of observation schema 1.0.0. See DATASET_PIPELINE for migration rules.

| Information category | Treatment |
| --- | --- |
| Current arrival timestamp, measured queue length, operational/busy counters | Existing arrival allowlist only, subject to prediction-time availability |
| Past arrival/service aggregates | Future transforms; require past-only availability and training-only fitting |
| Service start/end, observation end, abandonment and outcome | Targets/censoring/post-outcome evidence; excluded from predictors |
| Observation/location/run/scenario IDs, seeds, fingerprints, source/schema | Provenance/grouping; never automatically selected as model features |

No new transformations are implemented. The existing extractor rejects an origin
before arrival; current-arrival state is not known 15/30/60 minutes earlier. Planned
staffing is distinct from future realized operational counts. Real measurement latency
needs explicit treatment before forecasting. The model-input allowlist is unchanged.

Quality reports distinguish known waits, right-censored waits, still in service,
completed, abandoned and unknown. Known wait is a target-availability count, not a
mutually exclusive outcome; it overlaps in-service and completed. Reports include
all configurations, families and partitions, including zero-row groups. Missingness
is per raw field; it is not equivalent to sensor failure or unknown outcome.
