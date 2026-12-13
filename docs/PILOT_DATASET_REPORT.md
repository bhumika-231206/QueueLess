# Pilot dataset report

Measured on 2026-12-14 in the existing Windows/Python 3.12.10 environment.
Entirely synthetic; no measured cafeteria behavior, EDA or model training.

Dataset `queueless-pilot-v1`: **3,937 observations**, expected 3,864; 28 independent runs and 21 configurations. Counts fluctuate under Poisson arrivals. Fixed master seed: 2026121401. No seeds were rerolled.

## Composition and target availability

### Scenario families

| Group | Rows | Known wait | Waiting-censored | In service | Completed | Abandoned | Unknown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| normal_weekday | 488 | 487 | 1 | 7 | 480 | 0 | 0 |
| lunch_rush | 738 | 681 | 57 | 5 | 676 | 0 | 0 |
| quiet_afternoon | 278 | 278 | 0 | 4 | 274 | 0 | 0 |
| arrival_burst | 540 | 540 | 0 | 6 | 534 | 0 | 0 |
| counter_breakdown | 750 | 654 | 96 | 10 | 644 | 0 | 0 |
| understaffing | 718 | 569 | 149 | 7 | 562 | 0 | 0 |
| weekend | 425 | 425 | 0 | 3 | 422 | 0 | 0 |

### Partitions

| Group | Rows | Known wait | Waiting-censored | In service | Completed | Abandoned | Unknown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| train | 1744 | 1732 | 12 | 18 | 1714 | 0 | 0 |
| validation | 934 | 910 | 24 | 10 | 900 | 0 | 0 |
| test | 1259 | 992 | 267 | 14 | 978 | 0 | 0 |

### Configurations

| Group | Rows | Known wait | Waiting-censored | In service | Completed | Abandoned | Unknown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| normal_weekday-A | 232 | 231 | 1 | 4 | 227 | 0 | 0 |
| normal_weekday-B | 108 | 108 | 0 | 1 | 107 | 0 | 0 |
| normal_weekday-H | 148 | 148 | 0 | 2 | 146 | 0 | 0 |
| lunch_rush-A | 380 | 380 | 0 | 2 | 378 | 0 | 0 |
| lunch_rush-B | 132 | 132 | 0 | 0 | 132 | 0 | 0 |
| lunch_rush-H | 226 | 169 | 57 | 3 | 166 | 0 | 0 |
| quiet_afternoon-A | 117 | 117 | 0 | 2 | 115 | 0 | 0 |
| quiet_afternoon-B | 61 | 61 | 0 | 1 | 60 | 0 | 0 |
| quiet_afternoon-H | 100 | 100 | 0 | 1 | 99 | 0 | 0 |
| arrival_burst-A | 269 | 269 | 0 | 3 | 266 | 0 | 0 |
| arrival_burst-B | 92 | 92 | 0 | 1 | 91 | 0 | 0 |
| arrival_burst-H | 179 | 179 | 0 | 2 | 177 | 0 | 0 |
| counter_breakdown-A | 353 | 351 | 2 | 4 | 347 | 0 | 0 |
| counter_breakdown-B | 145 | 144 | 1 | 3 | 141 | 0 | 0 |
| counter_breakdown-H | 252 | 159 | 93 | 3 | 156 | 0 | 0 |
| understaffing-A | 353 | 321 | 32 | 4 | 317 | 0 | 0 |
| understaffing-B | 130 | 130 | 0 | 1 | 129 | 0 | 0 |
| understaffing-H | 235 | 118 | 117 | 2 | 116 | 0 | 0 |
| weekend-A | 194 | 194 | 0 | 1 | 193 | 0 | 0 |
| weekend-B | 112 | 112 | 0 | 1 | 111 | 0 | 0 |
| weekend-H | 119 | 119 | 0 | 1 | 118 | 0 | 0 |

Training/validation/test contain 14/7/7 whole runs. Test configurations are held out; validation uses independent runs of familiar A configurations. Row percentages are not run percentages.

Totals: 3,592 completed, 42 in service, 303 still waiting, zero abandoned and zero unknown. All 345 unfinished observations remain. Known waits = 3,592 + 42 = 3,634; known waits and outcomes overlap and must not be summed as disjoint categories.

## Missingness

| Field | Null count |
| --- | ---: |
| service_start_time | 303 |
| service_end_time | 345 |
| abandonment_time | 3,937 |
| incomplete_reason | 3,592 |

Every other raw field has zero nulls. Abandonment timestamps are absent because abandonment is not simulated. Completed records have no incomplete_reason. Missing service ends include both waiting and in-service records; missing starts identify censored waits. No target was imputed and no record was discarded.

## Integrity and reproducibility

Both original and temporary repeat passed full bundle validation: schema, timestamps, capacity, conservation, provenance, split/stream isolation, checksums and CSV/Parquet equality. Duplicate IDs: zero. Both exports also matched original simulation observations. All five deterministic artifact hashes matched across runs; the temporary repeat was removed. Manifest bytes differ because execution metadata is nondeterministic.

Logical digest: `5664c2e65313cd950743995927dcadad6353484cc5586ae6f4c6ac459091203e`.

Observation digest: `397ac97751507534555bf02d3177c17232eafc168977f1febcb795d00801c31f`.

Source digest: `f5021be8fb98f054615e4b66af5aeca3e6b0e8afd9ed3bbf3dd6592b709b6007`; Git revision `d1dcb8fc597cd82c2e2bc784eb54e275d3705424`, dirty=true. Source file inventory, exact environment, lock/file hashes and structural results are retained in PILOT_EVIDENCE.json and the ignored bundle manifest. No cross-platform equivalence is claimed.

## Actual performance and storage

| Measurement | Value |
| --- | ---: |
| simulation_seconds | 2.293592 s |
| csv_serialization_seconds | 0.453707 s |
| parquet_serialization_seconds | 0.236152 s |
| import_validation_seconds | 9.200245 s |
| checksum_seconds | 0.040079 s |
| total_generation_seconds | 23.866649 s |
| final_integrity_validation_seconds | 10.182020 s |
| observations.csv | 958,378 bytes (243.428 bytes/row) |
| observations.parquet | 204,979 bytes (52.065 bytes/row) |
| Python traced peak | 7,753,994 bytes (7.39 MiB) |
| Arrow pool peak | 1,138,624 bytes (1.09 MiB) |

Repeat total: 20.656 s. Python traced peak: 4,344,683 bytes. Instrumented total includes two complete import/validation passes. Timings exclude CLI startup and the last small manifest rewrite/publication operations. Checksum stage measures the five data artifacts. See DATASET_PIPELINE for stage definitions.

tracemalloc excludes many native allocations; the Arrow pool peak is process-lifetime, not RSS. Measurements cannot be added into total RAM. The warm repeat uses cached imports/metadata, so its lower peak is not a guaranteed memory reduction.

## Full-size extrapolation (not measured)

Using first-pilot measured cost per row, 100,000 observations project to:
- 606.2 seconds (10.1 minutes) generation, including instrumentation and internal validation.
- 24.34 MB CSV and 5.21 MB Parquet; 29.55 MB combined observation storage (decimal MB).
- A deliberately simple linear Python-allocation sensitivity gives 187.8 MiB versus the measured 7.39 MiB pilot peak. This is not a RAM bound or RSS forecast: sequential per-run state is released, but the dataset-wide uniqueness set grows. Native memory and interpreter overhead require separate measurement.

These extrapolations assume similar row sizes and per-run workloads; Parquet row-group overhead, configuration diversity, filesystem caching and validation cost may change. The proposed research config has 700 runs and expected 97,105 rows; scaling by runs instead gives about 9.9 minutes. Reserve extra disk for staging, manifests and any later approved repeat. No full dataset was generated.

## Verification and remaining limits

All 223 tests passed in 76.95 seconds, including all 183 original tests and the unchanged statistical suite. Ruff lint/format, pip check and hash-lock dry-run passed. New tests cover strict configurations, all outcome/null round trips, semantic manifest and split corruption, checksum tampering, empty runs, overwrite/full-generation refusal, failure cleanup, ingestion and deterministic replay.

Initial restricted test/pip and pilot attempts encountered temporary-directory permissions. Authorized retries succeeded. Parquet testing exposed missing Windows timezone-data support; standard-library UTC conversion fixed it without an additional dependency.

The pilot is a structural acceptance dataset, not evidence of ML or real-world predictive accuracy. Few runs per configuration, joint parameter shifts, initial-empty state, censoring and absent abandonment limit downstream claims. Full research generation remains disabled and requires separate approval after review.
