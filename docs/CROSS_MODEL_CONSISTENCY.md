# Prompt #033B: cross-model prediction consistency audit

Status: **confirmed model disagreement; public-release blocker**. This audit
uses frozen artifacts and the permitted development validation partition only.
It does not fit, calibrate, replace or modify any model or research dataset.

## Controlled synthetic demonstration

For the fictional snapshot recorded at 2026-01-15 12:03 UTC (queue 4,
operational counters 3, busy counters 3), the raw API and direct artifacts
agree exactly: standalone restricted Y15 is **6.5480074883 min**; the separate
interval-associated point is **4.8671274185 min** with its own bounds
**[3.2188829709, 6.5153718661] min**. The cumulative service-start
probabilities are P5 **0.0161767822**, P15 **0.0177034003**, and P30
**0.0177034029**. The frontend's `round(value * 1000) / 10` and one-decimal
formatting correctly show **1.6%**, **1.8%**, and **1.8%**. Its interval is
correctly attached to the separate interval point, not standalone XGBoost.

For one nonnegative wait distribution with cumulative probabilities F5 and F15,
E[min(W, 15)] is at least 15(1 - F15) = **14.734449 min**. Using both horizons
gives the tighter lower bound 5(1 - F5) + 10(1 - F15) = **14.742082 min**.
Thus standalone Y15 is **8.194075 min below** the probability-implied lower
bound. The separate interval point also falls below it, by **9.874955 min**.
These calculations compare model predictions, not an observed customer's wait.

## Root-cause checks

`tools/audit_cross_model_consistency.py` checks the controlled API response
against direct artifact inference, confirms that all five estimator pipelines
receive identical arrival-derived features, selects class `1` for each
conditional hazard, and reconstructs cumulative probabilities as
`1 - cumulative_product(1 - hazard)`. All checks passed. The API returns
probabilities as fractions in [0, 1]; the frontend multiplies by 100 for
display. No percentage, positive-class, hazard-conversion, preprocessing or
serving mismatch was found in this controlled case.

The restricted Y15 point and survival probabilities were trained separately.
The survival construction guarantees P5 <= P15 <= P30 but does **not** enforce
the integral relationship between its probabilities and either independent
point model. The discrepancy is a genuine cross-model disagreement. A separate
interval point differing from standalone XGBoost is expected; its interval
must never be presented as uncertainty around XGBoost.

## Permitted validation diagnostic

The frozen development loader returned **9,112 validation arrivals**; none
had zero operational counters. Without consulting outcomes or protected tests,
the audit compared each frozen point prediction with the feasible Y15 interval
implied by its survival P5/P15 predictions. With a 1e-9 numerical tolerance:

| Point model | Below implied lower bound | Above implied upper bound | Any violation | Largest violation |
| --- | ---: | ---: | ---: | ---: |
| Standalone XGBoost | 2,674 | 272 | **2,946 / 9,112 (32.33%)** | 0.153 min |
| Separate interval point | 2,635 | 270 | **2,905 / 9,112 (31.88%)** | 0.198 min |

The controlled demo is much farther outside these bounds than validation
rows. Validation has 103 rows with queue 4, active 3, busy 3; none has that
state within 15 minutes of 12:03 UTC. This is an input-support observation,
not proof of the discrepancy's causal mechanism. The validation counts are a
post hoc diagnostic, not a model-selection or accuracy result.

## Approved Phase 6A serving guard

For cumulative service-start probabilities F5 and F15, a nonnegative wait
distribution requires `5*(1-F5)+10*(1-F15) <= E[min(W,15)] <= 5+10*(1-F5)`.
The guard first requires finite probabilities in [0,1] with F5 <= F15 <= F30,
then tests each point separately against these inclusive bounds with **1e-9
minute** numerical slack. A pass is only a necessary feasibility check, not
proof of calibration, accuracy, or full distributional consistency.

The API retains frozen standalone XGBoost Y15 and the **separate** interval
point and its own bounds. It withholds service probabilities when their output
is missing/invalid or the standalone point violates the bound. It returns
`service_probabilities: null`, `probability_availability.status: withheld`,
an explicit reason code, and independent consistency statuses for standalone
and interval points. An interval-only disagreement is reported separately; it
does not reassign the interval or alter the standalone-based withholding rule.
The frontend displays unavailable, never 0%. Raw model outputs remain in
trusted offline diagnostics, not the guarded public response. No model output
is clipped, adjusted, recalibrated, replaced, or retrained by this policy.

The approved validation-only audit (see CROSS_MODEL_GUARD_EVIDENCE.json) found
**2,946/9,112** standalone violations and **2,905/9,112** interval-point
violations; **2,315/9,112** violated for both. The standalone-based guard
withholds probabilities for **2,946** and leaves them available for **6,166**
validation inputs. This is post hoc development evidence on synthetic inputs;
the guard does not establish accuracy or coverage on the remaining inputs.
The frozen Phase 3D evaluation and protected outcomes were not changed or
reopened. Public release still requires a trusted artifact distribution path
and the deployment security boundaries in DEPLOYMENT.md.
