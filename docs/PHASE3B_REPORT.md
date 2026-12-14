# Phase 3B standalone ML report

Synthetic development evaluation only. ID/OOD outcomes remain protected. No hybrid model was fitted.

Prerequisite commit: cfb7f829da64d483e0bb388dde4bbb9bad45d515. Experiment source state was dirty as recorded.
Config SHA-256: 7f5fe8bd07a5a82a00a6b6ee92c534b95903b78b924db68e6db5a5228ea210d9.
Feature identity: 12a79fc0ac0b496a4b43cfff555b8dd8619d00ff7ead569dc53eba4d825150a7.
Dataset logical digest: 7dfa8cb9631e33303ddaa34c771a9b02540038e6d8d087ed7bd90977d9232e27.
Numerical result digest: be5470c04f4c987996860f463f442117d6c339688da18ed5c7f44e0b536b73ac.
Runtime and serialization checksums are excluded from that numerical digest.

## Protocol and selection

Y15 is fitted directly; all primary predictions are bounded to [0,15]. Labels and schedule-only
eligibility reuse Phase 3A. Parameters are selected by training OOF pooled MAE. The fixed
0.05-minute validation tie band prefers queue-state, workload, linear, Ridge, XGBoost, forest.
Selected deployment candidate: **xgboost**. Best preferred ML candidate: **xgboost**.
Validation is selection-influenced evidence. No statistical/practical superiority claim follows.
Forest has the smallest validation MAE (0.4858); XGBoost (0.4892) is within the frozen
0.05-minute practical tie band and precedes forest in the declared simplicity/speed preference.
Queue-state and workload are outside that band. This choice did not trigger further tuning.

## Five frozen folds

| Fold | Training runs | Held runs | Training scoreable | Held observations | Held scoreable |
|---|---:|---:|---:|---:|---:|
|0|336|84|42023|11216|10589|
|1|336|84|41905|11313|10707|
|2|336|84|42056|11158|10556|
|3|336|84|42344|10862|10268|
|4|336|84|42120|11090|10492|

## Primary search (no expansion)

| Candidate | OOF MAE | OOF RMSE |
|---|---:|---:|
| linear | 2.1048 | 2.9568 |
| ridge_0.1 | 2.1048 | 2.9568 |
| ridge_1 | 2.1050 | 2.9569 |
| ridge_10 | 2.1062 | 2.9578 |
| ridge_100 | 2.1178 | 2.9670 |
| forest_0 | 0.4716 | 1.1350 |
| forest_1 | 0.4932 | 1.1982 |
| forest_2 | 0.4763 | 1.1456 |
| forest_3 | 0.4765 | 1.1458 |
| xgb_3_0.05 | 0.4772 | 1.1235 |
| xgb_3_0.1 | 0.4794 | 1.1266 |
| xgb_5_0.05 | 0.4784 | 1.1408 |
| xgb_5_0.1 | 0.4860 | 1.1585 |
| xgb_7_0.05 | 0.4888 | 1.1780 |
| xgb_7_0.1 | 0.4984 | 1.2031 |

Family winners: linear=linear, ridge=ridge_0.1, forest=forest_0, xgboost=xgb_3_0.05.

## Validation results

All error values are minutes; coverage is prediction availability among scoreable Y15 rows.
| Model | MAE | RMSE | Median AE | P90 AE | Bias | Coverage | Equal-run MAE |
|---|---:|---:|---:|---:|---:|---:|---:|
| queue_state | 0.6638 | 1.4218 | 0.1658 | 1.9454 | -0.0214 | 1.0000 | 0.5889 |
| queue_state_native | 0.6237 | 1.2704 | 0.1658 | 1.8785 | 0.0216 | 0.9956 | 0.5632 |
| global_mean | 5.8163 | 6.3612 | 5.3187 | 9.6813 | 0.2373 | 1.0000 | 5.5971 |
| global_median | 5.0132 | 7.5191 | 1.0655 | 13.9345 | -4.0160 | 1.0000 | 4.0666 |
| time_of_day | 5.6027 | 6.2149 | 5.9556 | 9.0444 | 0.2429 | 1.0000 | 5.4228 |
| workload | 0.7479 | 1.3024 | 0.4805 | 1.9822 | 0.3343 | 1.0000 | 0.6979 |
| mmc | 4.4186 | 6.4161 | 2.7791 | 10.6178 | -2.4191 | 0.9383 | 3.7094 |
| mm1 | undefined | undefined | undefined | undefined | undefined | 0.0000 | undefined |
| linear | 2.1427 | 2.9936 | 1.7745 | 5.3092 | 0.1043 | 1.0000 | 1.9477 |
| ridge | 2.1427 | 2.9936 | 1.7746 | 5.3093 | 0.1043 | 1.0000 | 1.9477 |
| forest | 0.4858 | 1.1293 | 0.0001 | 1.6728 | 0.0284 | 1.0000 | 0.4184 |
| xgboost | 0.4892 | 1.1171 | 0.0204 | 1.6417 | 0.0278 | 1.0000 | 0.4226 |

Raw clipping fractions over all validation arrivals: {"forest": 0.0, "linear": 0.2570237050043898, "ridge": 0.2570237050043898, "xgboost": 0.3253950834064969}.

Native/fallback baseline coverage and all regime tables are retained in PHASE3B_EVIDENCE.
The common supported ML/queue/workload cohort is recorded separately from mathematical-model cohorts.

## Paired comparisons

First minus second MAE. 2,000 whole-run draws within configuration; descriptive pointwise 95% intervals.
| Comparison | Customers / runs | Customer-weighted difference [CI] | Equal-run difference [CI] |
|---|---:|---:|---:|
| linear_minus_queue_state | 8587 / 70 | 1.4789 [1.3392, 1.6232] | 1.3588 [1.2521, 1.4666] |
| linear_minus_workload | 8587 / 70 | 1.3948 [1.2805, 1.5164] | 1.2498 [1.1598, 1.3466] |
| ridge_minus_queue_state | 8587 / 70 | 1.4789 [1.3392, 1.6232] | 1.3588 [1.2521, 1.4666] |
| ridge_minus_workload | 8587 / 70 | 1.3948 [1.2805, 1.5164] | 1.2499 [1.1598, 1.3466] |
| forest_minus_queue_state | 8587 / 70 | -0.1780 [-0.2315, -0.1238] | -0.1705 [-0.2072, -0.1336] |
| forest_minus_workload | 8587 / 70 | -0.2621 [-0.2793, -0.2436] | -0.2795 [-0.2948, -0.2638] |
| xgboost_minus_queue_state | 8587 / 70 | -0.1746 [-0.2261, -0.1231] | -0.1663 [-0.2014, -0.1319] |
| xgboost_minus_workload | 8587 / 70 | -0.2587 [-0.2751, -0.2417] | -0.2753 [-0.2892, -0.2604] |
| queue_state_minus_workload | 8587 / 70 | -0.0841 [-0.1426, -0.0251] | -0.1090 [-0.1501, -0.0673] |
| xgboost_minus_mmc | 8057 / 67 | -3.9143 [-4.1947, -3.6380] | -3.2771 [-3.4703, -3.0868] |

## Secondary targets

Fixed parameters from the selected ML family; no extra tuning.
Exact-known-wait conditions on observed service starts and is not censor-adjusted unrestricted accuracy.
| Target | Scoreable rows | MAE | RMSE | Equal-run MAE | Clipping |
|---|---:|---:|---:|---:|---:|
| y5 | 8928 | 0.2099 | 0.5184 | 0.1942 | 0.3719 |
| y30 | 8077 | 0.9703 | 2.1100 | 0.7831 | 0.3145 |
| known_wait_target | 8435 | 1.7815 | 4.1204 | 1.5430 | 0.2426 |

| Probability task | Rows | Brier | Mean probability | Event rate | Constant fallback |
|---|---:|---:|---:|---:|---|
| service_within_5 | 8928 | 0.0237 | 0.6439 | 0.6440 | False |
| service_within_15 | 8587 | 0.0192 | 0.7601 | 0.7564 | False |
| service_within_30 | 8077 | 0.0188 | 0.8542 | 0.8481 | False |

Decile calibration counts and sparse-bin flags are in the evidence. No post-hoc calibration was fitted.
Independent horizon predictions violate P5 <= P15 <= P30 on 3256 of 9112 arrivals (strict numerical comparison, no tolerance).
These are separate binary tasks, not a coherent survival distribution; no monotonic repair was fitted.

## Diagnostics

Ablations and learning curves use the best training-OOF candidate: forest_0.
| Ablation | OOF MAE | OOF RMSE |
|---|---:|---:|
| queue | 2.7243 | 4.1453 |
| counters | 0.5975 | 1.2410 |
| time | 0.4718 | 1.1233 |
| ratios | 0.4698 | 1.1323 |

| Training-run fraction | OOF MAE | OOF RMSE |
|---|---:|---:|
| 0.25 | 0.4941 | 1.1907 |
| 0.5 | 0.4826 | 1.1565 |
| 1 | 0.4716 | 1.1350 |

Joint permutation MAE increases on validation (derived features recomputed):
- queue_and_capacity: 5.9586 minutes, five fixed permutations.
- time: 0.0545 minutes, five fixed permutations.

The queue/capacity block is shuffled together to preserve counter relationships. These are
descriptive dependencies, not causal importance; correlated columns prevent unique attribution.
Standardized linear coefficients and residual time-band errors are recorded in full in evidence.
Removing queue information raises forest OOF MAE from 0.4716 to 2.7243 minutes; removing
counters raises it to 0.5975. Time removal is nearly neutral; removing ratios gives 0.4698.
These diagnostic differences did not change the frozen model schema or initiate tuning.
Learning-curve MAE decreases from 0.4941 to 0.4826 to 0.4716 as training runs increase.
Selected-ML residual UTC half-hour bands have MAE 0.1859–0.6767 minutes and signed
bias -0.1094–0.1574. The last band has only 49.28% target coverage; its smaller error
must not be interpreted as improvement on all late arrivals. Overall Y15 target coverage
is 8,587/9,112 (94.24%), distinct from 100% prediction coverage among scoreable rows.
Linear standardized coefficients include queue +5.8734, busy/active +5.0707 and
queue/active -2.3755 minutes per training standard deviation. Strong collinearity makes
individual signs unsuitable for causal interpretation. Missingness coefficients are zero
on this complete synthetic cohort, so realistic missingness robustness remains unmeasured.

## Artifacts, resources and verification

Estimator fits: 118; baseline fits: 6.
All persisted models verified identical predictions after reload.
Repeated selected-ML training exact prediction match: True.
Experiment wall time: 317.27 s; sampled peak RSS: 343.11 MiB (50 ms sampling).
Two estimator/BLAS threads, sequential fitting and a hard two-hour watchdog.
Representative fit timings and inference latency are in the evidence performance section.
Independent artifact replay: all 18 prediction arrays matched exactly.
Independent XGBoost warm single median: 9.70 ms; batch 1024 median: 12.61 ms.
The first attempt failed exact forest reload verification due to parallel summation order
(maximum repeated-prediction difference 5.33e-15). Single-thread forest inference fixed this
without changing seeds, grid, folds or statistical criteria. Its 80 estimator fits and six
baseline fits are additional to the verified run: total 198 estimator and 12 baseline fits.
The failed run took 273.30 s. Reserving 300 s for it and diagnosis gives 617.27 s cumulative
budget usage. All experiment stages completed within two hours.
Three logistic fits emitted a scikit-learn C-parameter deprecation warning; no convergence
failure occurred. The pinned release supports C=1; migration is a future compatibility task.
Dataset byte hashes matched before/after. The loader filters run IDs before Python outcome conversion.
Physical Arrow reads may span shared row groups; protected outcomes are not application-level objects.

All stages completed. Test/lint/lock verification is documented in PROGRESS.
No test partition accuracy or real-world predictive accuracy has been measured.
