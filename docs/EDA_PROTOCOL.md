# Phase 2 protocol frozen before development outcome analysis

Protocol version 1.0.0; fixed settings in configs/analysis/phase2_v1.json.
Config SHA-256 (UTF-8 with LF-normalized newlines): 0c5781bc475c18a573e080691589d245e7652f4f90491c0f06086ac09b9047e8. Frozen after clean release commit ff4c665 was verified.

Primary scope: training only. Validation is a separate protocol check and must include
an explicit purpose. ID/OOD outcomes are never returned by analysis access functions.
Structural validators may inspect all rows but expose only an integrity receipt.

Use 2,000 whole-run bootstrap replications, 95% percentile intervals, fixed seed
2026121502. Preserve configuration strata for pooled inference. No customer-level
resampling. Independent runs across configurations are not paired. Report support;
inferential intervals require at least 10 independent runs and 30 observations.
Tail P99 summaries require 100 known observations; smaller samples are undefined.
Quantiles use linear interpolation, SD uses ddof=1; skewness is bias-corrected and
undefined for constant or fewer than three values. Missing values stay missing.

Customer-weighted pooled quantiles differ from means of per-run quantiles. Run-weighted
means average valid run means equally and report excluded empty-target runs. Pooled
zero-wait fraction conditions on known waits; all-arrival lower/upper bounds include
unknown wait events without imputing them. Service summaries condition on completion.
All extremes remain. Run bootstrap intervals do not resolve censoring selection bias.

H1: descriptive congestion versus declared load, no general steady-state inference.
H2: variability is confounded with other variant changes; no causal test.
H3: no otherwise identical outage control; time-relative contrasts are descriptive.
H4: load/censoring association; no randomized causal inference.
H5: within-run Spearman correlation, aggregated over runs with cluster uncertainty.
H6: fixed queue counts stratified by variant/family, report support and uncertainty.
H7: compare burst and normal-weekday within A-D only if all non-arrival behavioral
settings match; estimate independent equal-run differences in mean known wait with
bootstrap intervals. Demand profiles are interventions in the simulator only.
No formal p-value family is declared; Holm is not applied to exploratory intervals.
No model/feature/hypothesis revision will use validation or test outcomes.

Censoring: event is service start; in-service waits are observed. WAITING uses cutoff
minus arrival; unknown/abandonment remain separate. Administrative censoring can be
informative through arrival time and congestion. KM by configuration and 30-minute
arrival band is conditional descriptive analysis, not asserted unbiased. Run bootstrap
bands are pointwise, not simultaneous. Unsupported medians/tails remain undefined.
Primary restricted horizon 15 minutes; sensitivities 5/30. Fixed-follow-up eligibility
is scheduled run end minus arrival >= horizon, regardless of observed completion.
These cohorts identify min(wait,horizon) under observed operating policies before
closing; do not infer hypothetical post-closing service. Do not extrapolate KM past
supported follow-up. Show numbers at risk and censor counts.

Offered load uses configured arrivals/minute divided by summed mean service rates.
Zero capacity is explicit (infinite offered load for positive demand; undefined 0/0).
Constant subcritical demand is only a stationary-input candidate: empty startup and
closing remain transient. 0.9<=rho<1 is near capacity; rho>=1 overloaded/critical.
Requested outages and observed operational counts differ under non-preemption.
Simulator parameters are retrospective research annotations, never model features.

Protocol/settings are not changed in response to outcomes. Any amendment must be
versioned and disclosed. Reports and notebooks retain dataset and analysis digests,
partition, settings, denominators, censor treatment and actual software versions.
