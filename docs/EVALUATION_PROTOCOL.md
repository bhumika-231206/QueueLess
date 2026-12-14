# QueueLess Phase 3A evaluation protocol

Fit empirical baselines and all learned rates on training only. Validation evaluates the frozen choices; it does not refit. ID and OOD test outcomes remain protected until Phase 3D. Schedule-only potential-follow-up cohorts are recorded independently of observed outcome; label eligibility additionally requires a supported and sufficiently observed outcome. Target eligibility and formulas are versioned in configs/evaluation/phase3a_v1.json.

The common comparison cohort is the intersection of eligible primary targets and available native predictions across compared methods. Report this cohort's size/composition and every method's native coverage separately. Fallback-augmented results are a separate table; abstention cannot improve the common-cohort ranking. Report target coverage and prediction availability, by run/configuration and predefined queue/load strata.

Metrics: MAE, RMSE, median absolute error, signed bias and P90 absolute error. Customer-weighted metrics pool eligible rows; run-weighted metrics first summarize within run and then weight runs equally. For binary service probabilities, report Brier score plus calibration-in-the-large (mean predicted probability and observed event rate) with denominators. Fixed-bin calibration is deferred until bin support and calibration thresholds are prespecified.

Paired intervals use 2,000 bootstrap draws of whole runs, stratified by configuration, fixed seed 2026121502. Compare per-run metric differences on identical common cohorts. If there are too few independent runs per stratum, report the limitation; never resample customers or widen intervals to force conclusions.

Exact-wait metrics are conditional on service start. Restricted-target metrics use scheduled potential follow-up cohorts and observed `min(W,tau)`. These estimands differ. Do not score censor lower bounds as exact waits. No formal superiority claim is predeclared. Test sets remain closed until Phase 3D.
