# QueueLess Phase 3A evaluation protocol

Fit empirical baselines and all learned rates on training only. Validation evaluates the frozen choices; it does not refit. ID and OOD test outcomes remain protected until Phase 3D. Schedule-only potential-follow-up cohorts are recorded independently of observed outcome; label eligibility additionally requires a supported and sufficiently observed outcome. Target eligibility and formulas are versioned in configs/evaluation/phase3a_v1.json.

The common comparison cohort is the intersection of eligible primary targets and available native predictions across compared methods. Report this cohort's size/composition and every method's native coverage separately. Fallback-augmented results are a separate table; abstention cannot improve the common-cohort ranking. Report target coverage and prediction availability, by run/configuration and predefined queue/load strata.

Metrics: MAE, RMSE, median absolute error, signed bias and P90 absolute error. Customer-weighted metrics pool eligible rows; run-weighted metrics first summarize within run and then weight runs equally. For binary service probabilities, report Brier score plus calibration-in-the-large (mean predicted probability and observed event rate) with denominators. Fixed-bin calibration is deferred until bin support and calibration thresholds are prespecified.

Paired intervals use 2,000 bootstrap draws of whole runs, stratified by configuration, fixed seed 2026121502. Compare per-run metric differences on identical common cohorts. If there are too few independent runs per stratum, report the limitation; never resample customers or widen intervals to force conclusions.

Exact-wait metrics are conditional on service start. Restricted-target metrics use scheduled potential follow-up cohorts and observed `min(W,tau)`. These estimands differ. Do not score censor lower bounds as exact waits. No formal superiority claim is predeclared. Test sets remain closed until Phase 3D.

## Phase 3D frozen final application

The subsequently approved Phase 3D protocol is fixed by
`configs/evaluation/phase3d_v1.json` (SHA-256
`8486aced37f4eb2ce18497f32871e29f3b8b0b8951d4493b1a1e1c5ae1547ff9`).
It opened ID and OOD separately after byte-hash verification and applied the
predeclared 0.05-minute practical-improvement rule to customer-weighted Y15 MAE
for preselected XGBoost versus queue-state. Equal-run results are secondary;
other pairs are descriptive and unadjusted. PHASE3D_PROTOCOL records slices,
exclusions, common cohorts and generalization limits. Results are in
PHASE3D_REPORT and PHASE3D_EVIDENCE.
