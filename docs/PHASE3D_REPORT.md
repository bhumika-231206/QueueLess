# Phase 3D final synthetic research evaluation

Frozen protocol SHA-256: `8486aced37f4eb2ce18497f32871e29f3b8b0b8951d4493b1a1e1c5ae1547ff9`. Standalone XGBoost was preselected before test access.
ID and OOD were evaluated separately without model fitting, tuning or recalibration.

## Restricted Y15 point prediction

Errors are minutes. Coverage is among scoreable targets; target eligibility is separate.
| Candidate | ID MAE | OOD MAE | ID RMSE | OOD RMSE | ID bias | OOD bias | ID/OOD equal-run MAE | ID/OOD prediction coverage | ID/OOD raw clipping |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| global_mean | 5.8550 | 7.1087 | 6.3842 | 7.7207 | 0.2500 | -4.0471 | 5.6222 / 6.6237 | 1.0000 / 1.0000 | undefined / undefined |
| global_median | 5.0226 | 8.7720 | 7.5314 | 10.5889 | -4.0032 | -8.3003 | 4.0255 / 7.4457 | 1.0000 / 1.0000 | undefined / undefined |
| time_of_day | 5.6054 | 6.6809 | 6.2008 | 7.3715 | 0.2502 | -4.0375 | 5.4210 / 6.2447 | 1.0000 / 1.0000 | undefined / undefined |
| queue_state | 0.6266 | 1.0457 | 1.2757 | 2.4816 | 0.0417 | -0.5893 | 0.5642 / 0.9397 | 1.0000 / 1.0000 | undefined / undefined |
| queue_state_native | 0.6266 | 0.6115 | 1.2757 | 1.3246 | 0.0417 | -0.1321 | 0.5642 / 0.6192 | 1.0000 / 0.9521 | undefined / undefined |
| workload | 0.7415 | 0.6950 | 1.2838 | 1.4368 | 0.2795 | -0.1696 | 0.6954 / 0.7430 | 1.0000 / 1.0000 | undefined / undefined |
| mm1 | undefined | undefined | undefined | undefined | undefined | undefined | undefined / undefined | 0.0000 / 0.0000 | undefined / undefined |
| mmc | 4.5124 | 8.1792 | 6.6571 | 9.9756 | -2.8746 | -7.9134 | 3.6964 / 6.9676 | 0.9583 / 1.0000 | undefined / undefined |
| forest | 0.4972 | 0.5547 | 1.1591 | 1.2982 | 0.0132 | -0.1954 | 0.4277 / 0.5623 | 1.0000 / 1.0000 | 0.0000 / 0.0000 |
| xgboost | 0.5089 | 0.5605 | 1.1588 | 1.2969 | 0.0117 | -0.2156 | 0.4384 / 0.5669 | 1.0000 / 1.0000 | 0.3316 / 0.3614 |
| workload_residual | 0.5100 | 0.5596 | 1.1592 | 1.2936 | 0.0088 | -0.2168 | 0.4394 / 0.5663 | 1.0000 / 1.0000 | 0.3099 / 0.3741 |
| queue_state_residual | 0.5095 | 0.5684 | 1.1599 | 1.2846 | 0.0102 | -0.2217 | 0.4382 / 0.5710 | 1.0000 / 1.0000 | 0.2435 / 0.2541 |
| interval_point | 0.5122 | 0.5618 | 1.1615 | 1.2951 | 0.0099 | -0.2167 | 0.4411 / 0.5686 | 1.0000 / 1.0000 | 0.2882 / 0.3133 |

ID has 8,623 scoreable Y15 targets from 9,099 arrivals; OOD has 22,181 from 23,388. Prediction coverage above is conditional on scoreability. Raw coverage among all arrivals and each pair's common cohort are separate fields in evidence.
Full scenario/load/capacity slices and unsupported states are in PHASE3D_EVIDENCE.json. The CSV table is docs/tables/phase3d_point.csv.

## Frozen paired whole-run comparisons

First minus second MAE; 2,000 configuration-stratified whole-run percentile resamples. Secondary intervals are descriptive, pointwise and unadjusted.
| Partition | Comparison | Difference [95% CI], min | Common customers / runs |
|---|---|---:|---:|
| ID | xgboost_minus_queue_state | -0.1177 [-0.1290, -0.1064] | 8623 / 70 |
| ID | xgboost_minus_forest | 0.0117 [0.0071, 0.0162] | 8623 / 70 |
| ID | xgboost_minus_workload | -0.2327 [-0.2486, -0.2161] | 8623 / 70 |
| ID | xgboost_minus_workload_residual | -0.0011 [-0.0028, 0.0007] | 8623 / 70 |
| ID | xgboost_minus_queue_state_residual | -0.0006 [-0.0033, 0.0025] | 8623 / 70 |
| ID | xgboost_minus_interval_point | -0.0033 [-0.0051, -0.0015] | 8623 / 70 |
| OOD | xgboost_minus_queue_state | -0.4853 [-0.6512, -0.3340] | 22181 / 140 |
| OOD | xgboost_minus_forest | 0.0058 [0.0012, 0.0107] | 22181 / 140 |
| OOD | xgboost_minus_workload | -0.1346 [-0.1475, -0.1210] | 22181 / 140 |
| OOD | xgboost_minus_workload_residual | 0.0009 [-0.0012, 0.0031] | 22181 / 140 |
| OOD | xgboost_minus_queue_state_residual | -0.0079 [-0.0151, -0.0017] | 22181 / 140 |
| OOD | xgboost_minus_interval_point | -0.0013 [-0.0063, 0.0036] | 22181 / 140 |

ID primary practical improvement rule met: **True** (upper CI strictly below -0.05 min).
OOD primary practical improvement rule met: **True** (upper CI strictly below -0.05 min).

The rule describes a practical difference among the observed configurations. It does not establish universal superiority. Equal-run intervals and all cohort composition are in evidence.

## ID-to-OOD change

| Candidate | Relative MAE degradation |
|---|---:|
| global_mean | 0.2141 |
| global_median | 0.7465 |
| time_of_day | 0.1919 |
| queue_state | 0.6689 |
| queue_state_native | -0.0241 |
| workload | -0.0627 |
| mm1 | undefined |
| mmc | 0.8126 |
| forest | 0.1156 |
| xgboost | 0.1013 |
| workload_residual | 0.0973 |
| queue_state_residual | 0.1157 |
| interval_point | 0.0969 |

Undefined uses null when the ID reference MAE is unavailable, nonfinite or nonpositive. OOD bootstrap uncertainty conditions on its held-out configurations, not arbitrary new configurations.
Native queue-state coverage differs between partitions (100% ID, 95.21% OOD), so its relative change is on different supported cohorts. Use common-cohort comparisons for like-for-like claims.

## Interval uncertainty

The interval belongs to its own fitted point model; it was never attached to standalone XGBoost.
| Partition | Customer coverage | Equal-run coverage | Mean width, min | Equal-run width, min | Scoreable |
|---|---:|---:|---:|---:|---:|
| ID | 0.8963 | 0.9139 | 2.1571 | 2.1059 | 8623 |
| OOD | 0.8784 | 0.8773 | 2.1475 | 2.1612 | 22181 |

ID queue_1_to_2: 0.7893 coverage over 826 scoreable arrivals.
ID queue_3_plus: 0.7906 coverage over 3252 scoreable arrivals.
OOD queue_1_to_2: 0.7124 coverage over 1773 scoreable arrivals.
OOD queue_3_plus: 0.8592 coverage over 14717 scoreable arrivals.

## Service probabilities

Independent and coherent models use identical eligible labels at each horizon. Fixed ten-bin calibration values, exclusions, equal-run Brier and prediction coverage are in evidence.
| Partition | Horizon | Independent Brier | Coherent Brier |
|---|---:|---:|---:|
| ID | 5 | 0.023777 | 0.023777 |
| ID | 15 | 0.017637 | 0.017699 |
| ID | 30 | 0.025665 | 0.025365 |
| OOD | 5 | 0.028739 | 0.028739 |
| OOD | 15 | 0.026392 | 0.026068 |
| OOD | 30 | 0.033962 | 0.033432 |

ID horizon ordering violations: 3330 independent, 0 coherent.
OOD horizon ordering violations: 3741 independent, 0 coherent.

## Prespecified failure slices

ID queue_0: 4545 scoreable customers / 70 runs; XGBoost MAE 0.1221 min.
ID queue_1_to_2: 826 scoreable customers / 62 runs; XGBoost MAE 1.2059 min.
ID queue_3_plus: 3252 scoreable customers / 47 runs; XGBoost MAE 0.8724 min.
ID capacity_1: 360 scoreable customers / 4 runs; XGBoost MAE undefined min.
ID capacity_2_plus: 8263 scoreable customers / 68 runs; XGBoost MAE 0.5227 min.
ID scenario_normal_weekday: 1053 scoreable customers / 10 runs; XGBoost MAE 0.3381 min.
ID scenario_counter_breakdown: 1546 scoreable customers / 10 runs; XGBoost MAE 0.7490 min.
ID scenario_weekend: 986 scoreable customers / 10 runs; XGBoost MAE 0.5326 min.
OOD queue_0: 5691 scoreable customers / 140 runs; XGBoost MAE 0.1854 min.
OOD queue_1_to_2: 1773 scoreable customers / 135 runs; XGBoost MAE 1.3990 min.
OOD queue_3_plus: 14717 scoreable customers / 127 runs; XGBoost MAE 0.6045 min.
OOD capacity_1: 0 scoreable customers / 0 runs; XGBoost MAE undefined min.
OOD capacity_2_plus: 22181 scoreable customers / 140 runs; XGBoost MAE 0.5605 min.
OOD scenario_normal_weekday: 2690 scoreable customers / 20 runs; XGBoost MAE 0.9932 min.
OOD scenario_counter_breakdown: 4120 scoreable customers / 20 runs; XGBoost MAE 0.5502 min.
OOD scenario_weekend: 2443 scoreable customers / 20 runs; XGBoost MAE 0.9097 min.

Slices below 30 scoreable customers or five runs retain counts but suppress metrics. The full frozen slice inventory, signed bias and large-error counts are in evidence.
One-counter ID arrivals span too few independent runs for a reported slice error; zero/missing-capacity and several load slices have no supported test cohort. No missing capacity was silently treated as zero.

## Execution, verification and limitations

ID runtime 15.79 s; peak sampled process-tree RSS 214.4 MiB at 100 ms intervals. This is a sampled estimate, not an exact OS peak.
OOD runtime 22.45 s; peak sampled process-tree RSS 232.8 MiB at 100 ms intervals. This is a sampled estimate, not an exact OS peak.

The original result receipts remain intact. Their interval-slice fields exposed metrics below the frozen minimum support; this consolidated report/evidence suppresses those values using the predeclared 30-customer/5-run rule. No scientific decision, model, result array, or protocol changed. Suppressed slice names are in evidence.
Both protected partitions replayed to identical deterministic result digests from frozen artifacts. The full regression suite passed 302 tests with three known scikit-learn logistic C deprecation warnings in 114.32 s.

Synthetic test results cannot establish real-world accuracy. Abandonment was not simulated as a competing event. Customer-level conformal coverage is not guaranteed, and conditional interval undercoverage remains a concern. No protected outcomes influenced candidate selection.
