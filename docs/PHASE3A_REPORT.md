# Phase 3A — Baseline evaluation report

## Scope and identity

This is a synthetic research_v1 baseline evaluation, not real-world accuracy evidence.
The frozen manifest SHA-256 is
`39410238a5e6915ffb690691d2b6e5479d6088f2619b6d74b10bab0d68d496f3`; its logical
dataset digest is
`7dfa8cb9631e33303ddaa34c771a9b02540038e6d8d087ed7bd90977d9232e27`. The dataset,
manifest and split assignments were not modified. The existing scope guard loaded only
training (55,639 rows) and validation (9,112 rows); neither test partition was read.
The repository was at `877f0f235681e45563df13b4b1b15a70929c5f3a` before these
uncommitted Phase 3A changes.

Primary outcome is `min(wait, 15 min)` among observations with scheduled potential
follow-up >=15 minutes and supported outcomes. Scoreable counts are 52,612 training
rows (94.56%) and 8,587 validation rows (94.24%). Schedule-only follow-up counts match
in this bundle because there are no unknown or abandonment outcomes. Secondary
scoreable counts are 54,621 / 8,928 at 5 minutes and 49,534 / 8,077 at 30 minutes.
Exact known waits are available for 51,682 / 8,435 observations. Unknown and
abandonment outcomes are not interpreted as completed service waits; this synthetic
dataset has no abandonment records.

## Restricted-wait performance

MAE/RMSE are minutes. Training results are resubstitution because those observations
fit the empirical baselines; validation is held out by simulation run and evaluates
those unchanged training-fitted baselines. No ID/OOD outcomes were evaluated.

| Baseline | Train MAE | Train RMSE | Validation MAE | Validation RMSE | Validation coverage |
|---|---:|---:|---:|---:|---:|
| Global mean | 5.954 | 6.489 | 5.816 | 6.361 | 100.00% |
| Global median | 5.246 | 7.759 | 5.013 | 7.519 | 100.00% |
| Time-of-day mean | 5.714 | 6.331 | 5.603 | 6.215 | 100.00% |
| Queue-state mean, fallback included | 0.650 | 1.410 | 0.664 | 1.422 | 100.00% |
| Workload clipped point | 0.709 | 1.258 | 0.748 | 1.302 | 100.00% |
| M/M/c restricted expectation | 4.661 | 6.761 | 4.419 | 6.416 | 93.83% |
| M/M/1 restricted expectation | unavailable | unavailable | unavailable | unavailable | 0% |

Equal-run-weighted MAE (minutes) gives each run equal influence:

| Baseline | Train | Validation |
|---|---:|---:|
| Global mean | 5.684 | 5.597 |
| Global median | 4.184 | 4.067 |
| Time-of-day mean | 5.495 | 5.423 |
| Queue-state mean, fallback included | 0.578 | 0.589 |
| Workload clipped point | 0.672 | 0.698 |
| Supported M/M/c | 3.807 | 3.709 |

Validation error details (minutes):

| Baseline | Median absolute error | Signed bias | P90 absolute error | Eligible-target coverage |
|---|---:|---:|---:|---:|
| Global mean | 5.319 | 0.237 | 9.681 | 94.24% |
| Global median | 1.065 | -4.016 | 13.935 | 94.24% |
| Time-of-day mean | 5.956 | 0.243 | 9.044 | 94.24% |
| Queue-state mean, fallback included | 0.166 | -0.021 | 1.945 | 94.24% |
| Workload clipped point | 0.481 | 0.334 | 1.982 | 94.24% |
| M/M/c restricted expectation | 2.779 | -2.419 | 10.618 | 94.24% |

Prediction coverage among primary eligible targets is 100% for global/time-of-day,
fallback queue-state, and workload baselines; 99.56% for native queue-state; and 93.83%
for M/M/c. M/M/1 has zero native coverage because all estimated states are unstable.

Queue-state native prediction coverage was 99.54% on training eligible rows and
99.56% on validation eligible rows; fallback-augmented coverage is 100%. M/M/c
unsupported counts are 2,845 training and 554 validation predictions from estimated
rho >=1. M/M/1 was unstable for all rows (lambda >= mu) and therefore correctly
returned no finite steady-state predictions. No unstable estimate was clipped into a
finite result. The workload heuristic had no unsupported states in these two
partitions; its implementation returns explicit reasons for unknown busy counts, zero
capacity and invalid inputs. The clipped workload estimate is a point heuristic, not
the M/M/c restricted expectation.

Predefined validation regimes for the fallback queue-state baseline:

| Regime | Customers | MAE | RMSE |
|---|---:|---:|---:|
| Queue empty | 4,467 | 0.287 | 0.556 |
| Queue length 1–2 | 854 | 1.212 | 1.659 |
| Queue length 3+ | 3,266 | 1.036 | 2.043 |
| Estimated rho 0.5–0.9 | 8,057 | 0.651 | 1.389 |
| Estimated rho >=1 | 530 | 0.861 | 1.854 |

Estimated load uses pooled training-only lambda and mu with the operational counter
count at arrival. No validation arrivals fell into the low-rho, near-capacity, or
zero-counter bins; this is a coarse diagnostic, not ground-truth load.

The training-only pooled rate estimates were 0.55197 arrivals/minute and 0.34684
services/counter/minute. Their mixed-scenario aggregate use is a transparent fallback,
not a locally causal service-rate or arrival-rate feature; stationarity is especially
questionable under bursts, staffing changes and outages.

## Paired whole-run uncertainty

The predeclared 2,000-resample stratified whole-run bootstrap uses seed `2026121502`.
Differences are `MAE(first) - MAE(second)` in minutes; positive values indicate greater
error for the first named baseline. Results are descriptive on the common cohort.

| Partition and paired comparison | Common customers / runs | Difference | 95% percentile interval |
|---|---:|---:|---:|
| Train: global mean minus M/M/c | 49,919 / 405 | 1.730 | [1.677, 1.787] |
| Validation: global mean minus M/M/c | 8,057 / 67 | 1.733 | [1.622, 1.849] |
| Train: time-of-day minus queue-state | 52,612 / 420 | 4.917 | [4.837, 4.991] |
| Validation: time-of-day minus queue-state | 8,587 / 70 | 4.834 | [4.673, 5.003] |

Common-cohort scenario membership is recorded in `PHASE3A_EVIDENCE.json` and the
ignored generated summaries. These paired results do not establish practical
superiority or generalization to real queues. The validation split consists of the
same synthetic scenario families, while held-out scenario configurations and real
observations remain unevaluated.

The M/M/c service-within-15 probability Brier scores were 0.2092 (training) and
0.1884 (validation), with coverage 94.88% and 93.83%, respectively. Mean predicted
probabilities (0.9690 / 0.9654) exceeded observed event rates (0.7721 / 0.7930),
showing substantial overprediction in these synthetic cohorts. These are only
calibration-in-the-large summaries; no claim of calibrated probabilities is made.

## Reproducibility and runtime

CLI commands are documented in README. Final measured runtime was 38.02 seconds for
training and 44.93 seconds for validation on the current Windows workspace. Generated
summaries are ignored beneath `artifacts/evaluation/`; deterministic result digests,
seeds, target counts, configuration and package inventory are recorded in
`PHASE3A_EVIDENCE.json`. Runtime is nondeterministic metadata and is excluded from the
summary digest. A repeated final validation run matched the digest in 57.23 seconds.
The Phase 3A config hash and deterministic result digests are captured in
`PHASE3A_EVIDENCE.json`.

During a separate validation run, sampled peak RSS across the evaluator process tree
was 195.7 MiB at 100 ms intervals; end-to-end wall time was 54.99 seconds under the
sampler. This is an approximate sampled high-water mark, not an exact OS peak.

Known limitations: evaluation is synthetic; training metrics are resubstitution;
time-of-day is UTC because no campus location timezone contract exists; history
availability is not proven; aggregate training rates pool heterogeneous regimes;
queue-state means can encode the simulator's stable scenario mechanics; M/M assumptions
do not hold during nonstationary demand and counter outages; prediction intervals and
real-world validation are outside Phase 3A. Validation must not be interpreted as a
campus cafeteria pilot or real-world accuracy.
