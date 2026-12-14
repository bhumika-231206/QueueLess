# QueueLess Phase 2 scientific EDA

## Executive summary

Primary scope is training only: 55,639 arrivals, 420 independent runs, 28 development configurations, seven families. Known waits are strongly right-skewed: pooled mean 9.636 minutes versus median 0.464. 3,957 arrivals (7.11%) were still waiting at closing. Results are synthetic descriptions, not real-world accuracy or causal conclusions.

## Dataset, scope and protocol

Frozen research_v1 was verified by manifest/file hashes and full structural validation. Phase 1 release ff4c665 and a clean working tree were confirmed before implementation. configs/analysis/phase2_v1.json and EDA_PROTOCOL.md were frozen before development-outcome analysis. Validation was not used: no separate check was needed. ID/OOD outcomes never enter returned analysis data or research decisions. Structural validators may inspect all records.

Dataset logical digest: `7dfa8cb9631e33303ddaa34c771a9b02540038e6d8d087ed7bd90977d9232e27`. Results digest: `d79b780501c6ad9aaa4e530374c2bdd99b14a40f187bbfa97ee6201eb14f857e`. Analysis environment and source are separately recorded in EDA_EVIDENCE.json; the generation manifest remains unchanged.

## Statistical methodology

Quantiles use linear interpolation; sample SD uses ddof=1 and skewness is bias-corrected. P99 requires 100 known observations. CIs use 2,000 whole-run bootstrap replications, 95% percentile limits and fixed seeds from the protocol. Pooled run inference preserves configuration strata. Conditional tables require 30 observations and 10 runs; undersupported estimates/intervals remain undefined. No individual-customer iid inference, fitted preprocessing or ML was performed.

Customer-weighted estimates pool eligible observations. Run-weighted estimates average valid run summaries equally. A mean of per-run P95 values is not the pooled P95. The declared formal comparison family is empty; no p-values or Holm correction were forced onto exploratory comparisons. All intervals are pointwise, not simultaneous.

## Descriptive findings

| Statistic | Known wait (minutes) | Completed service (minutes) |
| --- | ---: | ---: |
| n | 51682.0000 | 51108.0000 |
| mean | 9.6363 | 2.8831 |
| median | 0.4644 | 2.0000 |
| sd | 18.2997 | 2.6465 |
| iqr | 10.6584 | 1.4215 |
| p90 | 33.6391 | 5.7487 |
| p95 | 51.6790 | 8.1639 |
| p99 | 84.3965 | 13.8258 |
| skewness | 2.5847 | 3.1527 |
| min | 0.0000 | 0.0002 |
| max | 128.7598 | 40.3479 |

Zero wait occurs in 46.48% of known waits. Conservative all-arrival bounds are 43.18%?50.29%; these deliberately loose bounds treat missing targets as unresolved rather than exploiting positive censoring lower bounds. Missing waits: 3,957; missing completed-service durations: 4,531. No valid extreme was removed.

| Run-weighted summary | Estimate | 95% cluster-bootstrap interval |
| --- | ---: | --- |
| mean_wait | 8.5258 | [8.0382, 8.9874] |
| p95_wait | 19.3910 | [18.5383, 20.2723] |
| censored_fraction | 0.0502 | [0.0470, 0.0533] |

Censored fraction is a proportion; wait summaries are minutes. All 420 runs contributed. Higher-volume runs explain why the pooled mean differs from the equal-run mean; neither weighting is universally correct.

| Scenario family | Arrivals | Known mean (min) | Known P95 (min) | Waiting-censored |
| --- | ---: | ---: | ---: | ---: |
| arrival_burst | 7876 | 5.103 | 26.977 | 2.01% |
| counter_breakdown | 10415 | 8.385 | 40.231 | 6.89% |
| lunch_rush | 10298 | 16.872 | 61.723 | 4.96% |
| normal_weekday | 6916 | 0.837 | 5.061 | 0.46% |
| quiet_afternoon | 3714 | 0.118 | 0.612 | 0.05% |
| understaffing | 10311 | 25.017 | 85.695 | 24.58% |
| weekend | 6109 | 1.874 | 10.482 | 0.03% |

## Queueing and congestion findings

Configured arrivals/minute divided by observed operational capacity in customers/minute defines retrospective offered load. All approved counters within a configuration share a service mean; heterogeneous counter capacity requires counter identity and is explicitly rejected by this analysis adapter. Zero capacity is handled explicitly. These simulator parameters are not deployment features.

| Instantaneous regime | Arrivals | Known mean (min) | Waiting-censored |
| --- | ---: | ---: | ---: |
| critical_or_overloaded | 18239 | 26.057 | 17.28% |
| subcritical | 37400 | 2.866 | 2.16% |

There are no observed near-capacity (0.9<=rho<1) or zero-capacity arrivals in this dataset. Constant subcritical input settings are only stationary-input candidates: all runs start empty and end after four hours, so steady state is not established. Busy/operational counter plots are arrival-weighted snapshots, not continuous utilization. Changing demand and non-preemptive outages create history dependence; instantaneous rho cannot summarize accumulated congestion.

## Censoring and survival analysis

Known waits include 574 customers still in service. Completed customers: 51,108; still waiting: 3,957; abandonment and unknown outcomes: zero. No missing wait was imputed.

KM was computed in 224 configuration/30-minute arrival-band strata. Administrative censoring depends on arrival time, and congestion may still vary within a band; conditional independence is not proven. Curves are descriptive. Whole-run bootstrap bands are pointwise; sparse-tail bands and bands with no observed service starts are undefined. Nine strata have unsupported KM medians. All-censored curves at survival 1 do not establish zero uncertainty. Risk tables, follow-up maxima and censor counts are in the evidence.

Fixed-follow-up eligibility uses scheduled run end minus arrival, regardless of completion. For eligible observations, min(wait,tau) is observed: a customer still waiting through tau contributes tau to this restricted outcome, not to an imputed full waiting target. Results describe operating policies before closing, not hypothetical service after closing. Horizons are 15 minutes primary and 5/30 minutes sensitivity.

| Configuration | Horizon (min) | Eligible | Equal-run restricted mean (min) | 95% CI |
| --- | ---: | ---: | ---: | --- |
| normal_weekday-A | 5 | 1733 | 0.371 | [0.249, 0.538] |
| normal_weekday-A | 15 | 1654 | 0.467 | [0.259, 0.801] |
| normal_weekday-A | 30 | 1539 | 0.489 | [0.266, 0.846] |
| lunch_rush-D | 5 | 2940 | 4.258 | [4.133, 4.382] |
| lunch_rush-D | 15 | 2850 | 11.842 | [11.378, 12.258] |
| lunch_rush-D | 30 | 2714 | 21.256 | [19.858, 22.455] |
| understaffing-D | 5 | 2927 | 4.786 | [4.686, 4.866] |
| understaffing-D | 15 | 2793 | 13.575 | [12.935, 13.997] |
| understaffing-D | 30 | 2600 | 24.694 | [22.887, 26.063] |

The evidence also reports known-only means within each eligible cohort. Those means are unrestricted and must not be subtracted from restricted means as an estimate of censoring bias. Horizon/cohort changes alter the estimand. For normal_weekday-A at 15 minutes, its customer-weighted restricted mean equals the same-cohort known-only mean (0.484 minutes); overloaded settings do not support the same equivalence. Completed-only summaries can miss long waits that remain unresolved.

## Hypothesis assessments and effect sizes

| Hypothesis | Assessment |
| --- | --- |
| H1 | Not cleanly identifiable: no near-capacity support and finite transient runs. Overloaded regimes have longer known waits, but this does not establish a nonlinear steady-state response. |
| H2 | Not isolated: service variability changes with means, arrivals and/or staffing. No causal variability effect or formal test is reported. |
| H3 | Not isolated: outage family lacks an otherwise identical no-outage control. Its pooled tail differs from the center; before/after dynamics can be descriptive only. |
| H4 | Descriptive support: waiting censoring is more frequent for arrivals with critical/overloaded instantaneous load. Arrival-time and history effects remain. |
| H5 | Within-run associations are positive in supported configurations. A universal pooled correlation is undefined under the protocol because some strata have inadequate varying-state support. |
| H6 | Supported descriptively: the same queue count can have different conditional waits across settings, with multiple operational factors changing. |
| H7 | Matched non-arrival parameters pass the configuration gate for A-D. Burst-minus-normal contrasts show different finite-horizon known waits; they do not quantify error of an unimplemented steady-state model. |

For normal_weekday-A, mean within-run Spearman(queue, known wait) is 0.673 [0.620, 0.729]; for understaffing-D it is 0.965 [0.947, 0.979]. These describe known targets only. At queue length one, normal_weekday-A has equal-run mean 1.947 [1.698, 2.237] minutes versus D at 2.514 [2.297, 2.758]; this is an uncontrolled service/demand contrast.

| Variant | Burst minus normal equal-run known wait (min) | 95% bootstrap CI |
| --- | ---: | --- |
| A | 1.052 | [0.482, 1.636] |
| B | 0.123 | [0.069, 0.183] |
| C | 6.072 | [4.414, 8.116] |
| D | 8.161 | [6.655, 9.815] |

Each contrast uses 15 independent runs per group. Intervals are exploratory and unadjusted, not a family of confirmatory hypothesis tests. Outcomes condition on service having started, and demand changes the target-availability mix.

## Feature availability findings

The existing four-field arrival allowlist is unchanged. FEATURE_AVAILABILITY.md documents definitions, units, sources, earliest availability, missingness, leakage and current/future eligibility. Simulator rho, scenario labels, IDs, seeds and future service outcomes are excluded from deployable inputs. A future historical estimate must use only observations received by the prediction origin.

## Figures and notebooks

Seven PNG/SVG figure pairs are generated under artifacts/analysis/train/figures. Selected portfolio figures are tracked below. They show full ranges, label conditional denominators and retain extremes; log-scaled tails are explicit. Survival displays use a declared time grid with full follow-up maxima and risk counts in evidence.

![Known-wait distribution](figures/phase2/01_wait_distribution.png)

![Scenario and tail comparison](figures/phase2/02_scenario_tail.png)

![Associations and controlled configuration contrasts](figures/phase2/06_associations_contrasts.png)

Four source notebooks contain no saved outputs or absolute user paths. The execution tool runs each twice from fresh local venv kernels, compares numerical outputs and stores executed notebooks under ignored artifacts. Actual receipts are included in EDA_EVIDENCE after execution.

## Performance and reproducibility

Final primary run: 76.070 seconds, including 22.245 seconds for bootstrap/survival/associated calculations. Sampled peak RSS: 349,265,920 bytes (333.09 MiB), sampled every 50 ms; short peaks may be missed and notebook kernels are excluded. An earlier tracemalloc-instrumented diagnostic run took 326.760 seconds with 87,000,995 traced bytes; it preceded the all-censored interval fix and is not the final evidence run. Timing differences include instrumentation overhead.

The first report attempt failed on a scalar zero-duration KM prediction. A regression test and scalar normalization fixed it. Review then identified degenerate all-censored bands; these now remain undefined. Protocol seeds, replicate count, horizons and support criteria did not change. Actual full replay, notebook timings and verification gates are recorded in EDA_EVIDENCE and PROGRESS.

## Limitations and Phase 3 readiness

The synthetic design does not establish real-world prediction accuracy. Only 15 training runs per configuration limit tail precision; censoring and changing cohort eligibility limit direct comparisons. KM assumptions are unverified, and the operational history is richer than one queue-count snapshot. Some hypotheses need a future separately authorized controlled simulation design. Validation and final test outcomes have not informed this report.

Recommended mathematical baselines: training-only unconditional/time-of-window summaries, a transparent queue-workload heuristic using past service-rate estimates, and an M/M/c reference only when its homogeneity, stationarity and stability assumptions are defensible. Do not deploy simulator-true rates as inputs. Candidate current-arrival features are the existing allowlist; past arrival/service summaries and published schedules require explicit availability contracts.

Phase 3 should define whether it predicts time-to-service under closing policies or a restricted outcome. Consider censor-aware objectives or separate target-availability evaluation; abandonment later requires competing-risk treatment. Report MAE/RMSE and tail errors for known targets with coverage, plus suitable censor-aware metrics such as restricted-mean error or carefully justified survival scores. Any IPCW metric needs censor-model and positivity assumptions. Use whole-run uncertainty, validation for tuning and untouched ID/OOD evaluation only after the protocol is fixed. These are recommendations only; no model or fitted transform was implemented.

## Method and software references

- [SciPy bootstrap API](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html): resampling concepts; QueueLess resamples whole runs and preserves configuration strata.
- [Lifelines KaplanMeierFitter](https://lifelines.readthedocs.io/en/stable/fitters/univariate/KaplanMeierFitter.html): point estimates; QueueLess supplies cluster uncertainty and support limits.
- [Lifelines restricted-mean utilities](https://lifelines.readthedocs.io/en/stable/lifelines.utils.html): background; the reported restricted means use directly observed fixed-follow-up cohort outcomes.

## Notebook and numerical replay receipt

The full numerical result digest matched on independent replay in 61.888 seconds. All four notebooks executed twice from fresh kernels with identical numerical outputs. Total time across eight executions was 378.555 seconds; individual times are in EDA_EVIDENCE. Jupyter emitted TCP transport warnings during local kernel startup; no remote notebook server was configured. No notebook execution failed.


## Final verification

248 tests passed (all 223 original tests preserved) in 214.82 seconds; two warnings
came from empty legends in sparse figure fixtures. The test run overlapped the
read-only dataset validation and is not an isolated timing benchmark. Ruff lint and
format checks, pip check, 62-distribution hash-lock verification, Git whitespace and
ignore checks passed. Post-analysis full dataset validation returned valid=true,
97,238 records and the original logical digest. Notebook TCP startup warnings and
the earlier corrected edge cases are recorded in EDA_EVIDENCE and PROGRESS.
