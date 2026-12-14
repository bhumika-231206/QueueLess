# Phase 3C Stage 4: coherent service probabilities

Three training-only logistic models estimate conditional hazards for service start
in `[0,5]`, `(5,15]` and `(15,30]` minutes. The first interval includes immediate
service at zero. Later risk sets exclude customers already served at or before the
left boundary. An interval row is labeled only when service start is known or a
waiting observation is confirmed through the right boundary; scheduled potential
follow-up must also reach that boundary. Abandoned and unknown outcomes are
excluded, never recoded as no service. This is a service-start model conditional
on the observed competing-event policy, not a full competing-risks model.

At-risk training counts/events: 54,621/34,359; 19,527/5,851; 12,735/4,700.
The three hazards `h1,h2,h3` produce cumulative probabilities
`1−(1−h1)`, `1−(1−h1)(1−h2)`, and `1−(1−h1)(1−h2)(1−h3)`.
Thus `0 ≤ P5 ≤ P15 ≤ P30 ≤ 1` by construction. The existing arrival transformer,
median imputation, scaling, logistic settings and seed are reused without search.

| Horizon | Scoreable validation / excluded | Coherent Brier | Independent Phase 3B Brier | Coherent equal-run Brier | Independent equal-run Brier |
|---|---:|---:|---:|---:|---:|
| 5 min | 8,928 / 184 | 0.023669 | 0.023669 | 0.020547 | 0.020547 |
| 15 min | 8,587 / 525 | 0.019099 | 0.019234 | 0.014611 | 0.014695 |
| 30 min | 8,077 / 1,035 | 0.018484 | 0.018767 | 0.013493 | 0.013670 |

Both methods predict every scoreable row. Each horizon comparison uses exactly the
same eligible validation labels and rows. Horizon-ordering violations across all
9,112 validation arrivals: **3,256 before; zero after**. Fixed-decile calibration
bin counts, predicted means, event rates, and sparse-bin flags for each method and
horizon are retained in ignored `artifacts/ml/phase3c_stage4_v1/results.json`.
No post-hoc calibration or threshold tuning was fitted.

Three hazard fits took **0.351 s** in the measured process. Full 9,112-row inference
took **29.11 ms**; warm 1,024-row inference median over 20 repeats was **20.92 ms**.
The saved artifact reloaded with bit-identical probabilities. Three focused tests
passed; focused Ruff lint/format and Git whitespace checks passed. The first
sandboxed test attempt failed because Windows temp access was denied; the authorized
rerun passed. The pinned scikit-learn logistic `C` setting emitted three deprecation
warnings, without convergence failures.

These are synthetic, development-validation results. No confidence interval for
the small Brier differences was predeclared, so no superiority claim follows.
Censoring and end-of-run follow-up restrict the observable cohort. Abandonment is
excluded rather than modeled as a competing risk; the frozen simulator data contain
no abandonment events. Calibration on unseen configurations, real measurements,
and ID/OOD test partitions remains unknown. Existing point, hybrid and interval
artifacts and the frozen dataset were unchanged.
