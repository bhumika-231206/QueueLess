# Full synthetic research dataset report

Generated 2026-12-14 from the fixed research_v1 schedule. This is structural quality reporting, not ML evaluation or target exploration.

Expected arrivals 97,105.0; actual **97,238**. Exactly 700 independent runs, 35 distinct behavioral configurations and seven scenario families. No count truncation or seed rerolling.

## Partitions

| Partition | Runs | Rows | Row share |
| --- | ---: | ---: | ---: |
| train | 420 | 55,639 | 57.22% |
| validation | 70 | 9,112 | 9.37% |
| id_test | 70 | 9,099 | 9.36% |
| ood_test | 140 | 23,388 | 24.05% |

Run shares are exactly 60/10/10/20 percent. Whole runs and their independent random streams stay in one partition. ID test uses familiar A-D configurations; OOD test holds out H behavior from all development partitions. Assignments were fixed before simulation.

## Target availability and outcomes

Known waits overlap completed and in-service outcomes. Still-waiting customers have right-censored waits. Percentages below use each group as denominator.

### Scenario families

| Group | Rows | Known waits | Censored waits | Completed | Still waiting | In service | Abandoned | Unknown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| normal_weekday | 12038 | 11961 (99.4%) | 77 (0.6%) | 11806 (98.1%) | 77 (0.6%) | 155 (1.3%) | 0 (0.0%) | 0 (0.0%) |
| lunch_rush | 17930 | 16347 (91.2%) | 1583 (8.8%) | 16159 (90.1%) | 1583 (8.8%) | 188 (1.0%) | 0 (0.0%) | 0 (0.0%) |
| quiet_afternoon | 6332 | 6330 (100.0%) | 2 (0.0%) | 6240 (98.5%) | 2 (0.0%) | 90 (1.4%) | 0 (0.0%) | 0 (0.0%) |
| arrival_burst | 13995 | 13573 (97.0%) | 422 (3.0%) | 13384 (95.6%) | 422 (3.0%) | 189 (1.4%) | 0 (0.0%) | 0 (0.0%) |
| counter_breakdown | 18113 | 16059 (88.7%) | 2054 (11.3%) | 15848 (87.5%) | 2054 (11.3%) | 211 (1.2%) | 0 (0.0%) | 0 (0.0%) |
| understaffing | 18135 | 12776 (70.4%) | 5359 (29.6%) | 12613 (69.6%) | 5359 (29.6%) | 163 (0.9%) | 0 (0.0%) | 0 (0.0%) |
| weekend | 10695 | 10663 (99.7%) | 32 (0.3%) | 10586 (99.0%) | 32 (0.3%) | 77 (0.7%) | 0 (0.0%) | 0 (0.0%) |

### Configurations

| Group | Rows | Known waits | Censored waits | Completed | Still waiting | In service | Abandoned | Unknown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| normal_weekday-A | 2355 | 2355 (100.0%) | 0 (0.0%) | 2325 (98.7%) | 0 (0.0%) | 30 (1.3%) | 0 (0.0%) | 0 (0.0%) |
| normal_weekday-B | 1935 | 1935 (100.0%) | 0 (0.0%) | 1927 (99.6%) | 0 (0.0%) | 8 (0.4%) | 0 (0.0%) | 0 (0.0%) |
| normal_weekday-C | 2144 | 2138 (99.7%) | 6 (0.3%) | 2113 (98.6%) | 6 (0.3%) | 25 (1.2%) | 0 (0.0%) | 0 (0.0%) |
| normal_weekday-D | 2745 | 2706 (98.6%) | 39 (1.4%) | 2656 (96.8%) | 39 (1.4%) | 50 (1.8%) | 0 (0.0%) | 0 (0.0%) |
| normal_weekday-H | 2859 | 2827 (98.9%) | 32 (1.1%) | 2785 (97.4%) | 32 (1.1%) | 42 (1.5%) | 0 (0.0%) | 0 (0.0%) |
| lunch_rush-A | 3574 | 3566 (99.8%) | 8 (0.2%) | 3538 (99.0%) | 8 (0.2%) | 28 (0.8%) | 0 (0.0%) | 0 (0.0%) |
| lunch_rush-B | 2926 | 2926 (100.0%) | 0 (0.0%) | 2908 (99.4%) | 0 (0.0%) | 18 (0.6%) | 0 (0.0%) | 0 (0.0%) |
| lunch_rush-C | 3232 | 3216 (99.5%) | 16 (0.5%) | 3192 (98.8%) | 16 (0.5%) | 24 (0.7%) | 0 (0.0%) | 0 (0.0%) |
| lunch_rush-D | 3923 | 3287 (83.8%) | 636 (16.2%) | 3229 (82.3%) | 636 (16.2%) | 58 (1.5%) | 0 (0.0%) | 0 (0.0%) |
| lunch_rush-H | 4275 | 3352 (78.4%) | 923 (21.6%) | 3292 (77.0%) | 923 (21.6%) | 60 (1.4%) | 0 (0.0%) | 0 (0.0%) |
| quiet_afternoon-A | 1192 | 1192 (100.0%) | 0 (0.0%) | 1174 (98.5%) | 0 (0.0%) | 18 (1.5%) | 0 (0.0%) | 0 (0.0%) |
| quiet_afternoon-B | 1196 | 1196 (100.0%) | 0 (0.0%) | 1186 (99.2%) | 0 (0.0%) | 10 (0.8%) | 0 (0.0%) | 0 (0.0%) |
| quiet_afternoon-C | 1185 | 1185 (100.0%) | 0 (0.0%) | 1170 (98.7%) | 0 (0.0%) | 15 (1.3%) | 0 (0.0%) | 0 (0.0%) |
| quiet_afternoon-D | 1274 | 1272 (99.8%) | 2 (0.2%) | 1253 (98.4%) | 2 (0.2%) | 19 (1.5%) | 0 (0.0%) | 0 (0.0%) |
| quiet_afternoon-H | 1485 | 1485 (100.0%) | 0 (0.0%) | 1457 (98.1%) | 0 (0.0%) | 28 (1.9%) | 0 (0.0%) | 0 (0.0%) |
| arrival_burst-A | 2707 | 2705 (99.9%) | 2 (0.1%) | 2669 (98.6%) | 2 (0.1%) | 36 (1.3%) | 0 (0.0%) | 0 (0.0%) |
| arrival_burst-B | 2043 | 2043 (100.0%) | 0 (0.0%) | 2025 (99.1%) | 0 (0.0%) | 18 (0.9%) | 0 (0.0%) | 0 (0.0%) |
| arrival_burst-C | 2629 | 2624 (99.8%) | 5 (0.2%) | 2603 (99.0%) | 5 (0.2%) | 21 (0.8%) | 0 (0.0%) | 0 (0.0%) |
| arrival_burst-D | 3172 | 2967 (93.5%) | 205 (6.5%) | 2911 (91.8%) | 205 (6.5%) | 56 (1.8%) | 0 (0.0%) | 0 (0.0%) |
| arrival_burst-H | 3444 | 3234 (93.9%) | 210 (6.1%) | 3176 (92.2%) | 210 (6.1%) | 58 (1.7%) | 0 (0.0%) | 0 (0.0%) |
| counter_breakdown-A | 3547 | 3500 (98.7%) | 47 (1.3%) | 3467 (97.7%) | 47 (1.3%) | 33 (0.9%) | 0 (0.0%) | 0 (0.0%) |
| counter_breakdown-B | 2877 | 2876 (100.0%) | 1 (0.0%) | 2855 (99.2%) | 1 (0.0%) | 21 (0.7%) | 0 (0.0%) | 0 (0.0%) |
| counter_breakdown-C | 3245 | 3164 (97.5%) | 81 (2.5%) | 3127 (96.4%) | 81 (2.5%) | 37 (1.1%) | 0 (0.0%) | 0 (0.0%) |
| counter_breakdown-D | 4074 | 3303 (81.1%) | 771 (18.9%) | 3243 (79.6%) | 771 (18.9%) | 60 (1.5%) | 0 (0.0%) | 0 (0.0%) |
| counter_breakdown-H | 4370 | 3216 (73.6%) | 1154 (26.4%) | 3156 (72.2%) | 1154 (26.4%) | 60 (1.4%) | 0 (0.0%) | 0 (0.0%) |
| understaffing-A | 3671 | 3058 (83.3%) | 613 (16.7%) | 3018 (82.2%) | 613 (16.7%) | 40 (1.1%) | 0 (0.0%) | 0 (0.0%) |
| understaffing-B | 2839 | 2833 (99.8%) | 6 (0.2%) | 2810 (99.0%) | 6 (0.2%) | 23 (0.8%) | 0 (0.0%) | 0 (0.0%) |
| understaffing-C | 3280 | 1943 (59.2%) | 1337 (40.8%) | 1923 (58.6%) | 1337 (40.8%) | 20 (0.6%) | 0 (0.0%) | 0 (0.0%) |
| understaffing-D | 3913 | 2452 (62.7%) | 1461 (37.3%) | 2412 (61.6%) | 1461 (37.3%) | 40 (1.0%) | 0 (0.0%) | 0 (0.0%) |
| understaffing-H | 4432 | 2490 (56.2%) | 1942 (43.8%) | 2450 (55.3%) | 1942 (43.8%) | 40 (0.9%) | 0 (0.0%) | 0 (0.0%) |
| weekend-A | 2104 | 2104 (100.0%) | 0 (0.0%) | 2095 (99.6%) | 0 (0.0%) | 9 (0.4%) | 0 (0.0%) | 0 (0.0%) |
| weekend-B | 1838 | 1838 (100.0%) | 0 (0.0%) | 1826 (99.3%) | 0 (0.0%) | 12 (0.7%) | 0 (0.0%) | 0 (0.0%) |
| weekend-C | 1921 | 1920 (99.9%) | 1 (0.1%) | 1900 (98.9%) | 1 (0.1%) | 20 (1.0%) | 0 (0.0%) | 0 (0.0%) |
| weekend-D | 2309 | 2308 (100.0%) | 1 (0.0%) | 2291 (99.2%) | 1 (0.0%) | 17 (0.7%) | 0 (0.0%) | 0 (0.0%) |
| weekend-H | 2523 | 2493 (98.8%) | 30 (1.2%) | 2474 (98.1%) | 30 (1.2%) | 19 (0.8%) | 0 (0.0%) | 0 (0.0%) |

### Partitions

| Group | Rows | Known waits | Censored waits | Completed | Still waiting | In service | Abandoned | Unknown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| train | 55639 | 51682 (92.9%) | 3957 (7.1%) | 51108 (91.9%) | 3957 (7.1%) | 574 (1.0%) | 0 (0.0%) | 0 (0.0%) |
| validation | 9112 | 8435 (92.6%) | 677 (7.4%) | 8337 (91.5%) | 677 (7.4%) | 98 (1.1%) | 0 (0.0%) | 0 (0.0%) |
| id_test | 9099 | 8495 (93.4%) | 604 (6.6%) | 8401 (92.3%) | 604 (6.6%) | 94 (1.0%) | 0 (0.0%) | 0 (0.0%) |
| ood_test | 23388 | 19097 (81.7%) | 4291 (18.3%) | 18790 (80.3%) | 4291 (18.3%) | 307 (1.3%) | 0 (0.0%) | 0 (0.0%) |

## Missingness

| Field | Missing | Percent |
| --- | ---: | ---: |
| service_start_time | 9,529 | 9.80% |
| service_end_time | 10,602 | 10.90% |
| abandonment_time | 97,238 | 100.00% |
| incomplete_reason | 86,636 | 89.10% |

All other schema fields have zero missing values. All incomplete records remain; no target was imputed. Abandonment is not simulated. Missing service starts are waiting-censored records; missing ends include waiting and in-service records.

Censoring creates selection bias in complete-case waiting-time analysis: under overload, long waits are more likely to remain unfinished at closing. Future evaluation must report target coverage and use appropriate censoring-aware methods. Closing policies were not changed after observation.

## Integrity and frozen identity

Internal validation and an independent CLI validation passed. Checks covered strict schema, UTC ordering, duplicate IDs, conservation, counter bounds, provenance, split and stream isolation, scenario fingerprints, CSV/Parquet equality, logical content and all file checksums. Duplicate IDs: zero.

- Manifest SHA-256: `39410238a5e6915ffb690691d2b6e5479d6088f2619b6d74b10bab0d68d496f3`
- Logical digest: `7dfa8cb9631e33303ddaa34c771a9b02540038e6d8d087ed7bd90977d9232e27`
- Observation digest: `7c402d0c901227769557860d0822e4941fdb3ad92e524779931a71dd9b2aed6a`
- Source digest: `ac026b0d5bae88d20a7dd85861b06e016757f700f95194fbae406f13d6d85f35`
- Dependency lock SHA-256: `d0604a8450c2b7087b4d8b7893632c6098e94ea865240e736fa9d559920d4071`
- Version: `1.0.0`; source revision `3053dce57486bf6acc108c7a1fcd3a1aca2c4f5e` (dirty=true); master seed `2026121402`.

The ignored bundle manifest preserves all 700 run records, split assignments, child seeds, environment versions and 35 configuration fingerprints. RESEARCH_DATASET_EVIDENCE.json preserves hashes, aggregate counts and the source inventory. Generation refuses overwrite; changed assumptions require a new version.

## Actual performance and storage

| Measurement | Actual |
| --- | ---: |
| simulation_seconds | 45.481 s |
| csv_serialization_seconds | 9.516 s |
| parquet_serialization_seconds | 4.904 s |
| import_validation_seconds | 225.726 s |
| checksum_seconds | 0.062 s |
| total_generation_seconds | 532.849 s |
| final_integrity_validation_seconds | 228.626 s |
| observations.csv | 23,566,819 bytes; 242.36 bytes/row |
| observations.parquet | 5,058,475 bytes; 52.02 bytes/row |
| Python traced peak | 29,618,125 bytes (28.25 MiB) |
| Arrow pool peak | 7,918,912 bytes (7.55 MiB) |

Pilot-based 100k-row estimate was 606.2 s; actual 97,238-row generation took 532.8 s. Prior CSV/Parquet projections were 24.34/5.21 MB; actual sizes were 23.57/5.06 MB. Two full validation passes dominate time.

Tracemalloc excludes native allocations. Arrow pool peak is process-lifetime and not total RSS. One process snapshot during validation showed about 142 MB working set; no peak RSS was measured. Stage timings include instrumentation and exclude CLI startup and final small publication operations.

## Research protection and limitations

ID and OOD test partitions are reserved for final model evaluation. Phase 2 and 3 may check their structural integrity, but must not use test outcomes to choose features, models, hyperparameters, calibration or thresholds. Fit preprocessing on training only; use validation for tuning.

This is synthetic data with independent Poisson arrivals, FIFO, empty initial state and no abandonment or group arrivals. H changes multiple factors jointly. It does not establish real-world accuracy or cafeteria behavior. Cross-platform reproducibility has not been verified.

## Reproduction

Use the recorded source digest and exact Windows/Python 3.12 lock. The following is a documented reproduction command, not an executed second full generation:

```powershell
& .\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements/windows-py312.lock
& .\.venv\Scripts\python.exe -m pip install -e . --no-deps --no-build-isolation
& .\.venv\Scripts\python.exe -m queueless.data generate --config configs/datasets/research_v1.json --output data/synthetic/research-v1-reproduction
& .\.venv\Scripts\python.exe -m queueless.data validate data/synthetic/research-v1-reproduction
```

Never overwrite `queueless-research-v1`; use a new dataset version for future changes.
