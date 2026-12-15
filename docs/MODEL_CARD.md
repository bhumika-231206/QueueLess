# QueueLess Phase 3B model card

> Phase 6A serving update: independently trained service probabilities can
> disagree with the restricted Y15 point. On 9,112 synthetic development
> validation inputs, 2,946 standalone point/probability pairs violated
> necessary feasibility bounds. The API now withholds probabilities in those
> states while retaining the unchanged standalone and separate interval
> models. The interval belongs only to its own point model. A guard pass is
> not a calibration or accuracy guarantee. See CROSS_MODEL_CONSISTENCY.md.

Selected development candidate: **xgboost**.
Best preferred standalone ML candidate: **xgboost**.
Task: expected restricted current-arrival wait Y15 in minutes, bounded to [0,15].
Intended use: synthetic research comparison and portfolio demonstration.
Not validated for live operational decisions, future-horizon forecasts, or real campus queues.

Inputs are arrival measurements and approved deterministic derivatives. Unknowns are explicit;
invalid counts fail. Historical measurements and configuration labels are excluded.
Model metadata binds feature/config/dataset identity and preprocessing to each artifact.
Only trusted local joblib files may be loaded. Checksum validation does not make untrusted pickle safe.

Selection used held-out simulation-run validation and the frozen 0.05-minute practical tie rule.
Both ID/OOD partitions remain protected until Phase 3D. Generalization to new configurations and
real-world measurement missingness remains unverified. Probability horizons are independent tasks.

See ML_PROTOCOL, PHASE3B_REPORT and PHASE3B_EVIDENCE for cohorts, errors, paired intervals,
resources, replay checks, coefficients and limitations.
Evidence SHA-256: 4ab1cf8309d10e314a3ac62c80558c8fca5afb6ce5b887176acc9aa30945e647.

## Phase 3C extension

Standalone XGBoost remains the restricted-Y15 development candidate. The workload
and queue-state residual hybrids are frozen alternatives for Phase 3D; neither
improved standalone validation MAE. The separate nominal-90% interval model covered
89.94% of scoreable synthetic validation arrivals but only about 80% of arrivals
with a nonempty queue. No customer-level conformal guarantee is established.
Three conditional-hazard models yield coherent 5/15/30-minute service probabilities;
their small Brier improvements are descriptive. Abandonment is excluded rather than
modeled as a competing event. No real-world or OOD performance is known. Artifacts
are trusted-local only. See PHASE3C_REPORT and PHASE3C_EVIDENCE for frozen identities.

## Phase 3D final synthetic evaluation

Preselected standalone XGBoost Y15 MAE was 0.5089 minutes on ID and 0.5605 on
held-configuration OOD, a 10.13% relative increase. Its predeclared comparison
against queue-state met the practical-improvement CI criterion in both partitions.
Forest had slightly lower MAE (0.4972 ID, 0.5547 OOD), but no test-driven candidate
replacement was made. Queue-state fallback was much worse on OOD; native coverage
was only 95.21%, so native-only errors use a different cohort.

The separate nominal-90% interval covered 89.63% ID and 87.84% OOD overall, with
substantial nonempty-queue undercoverage. Coherent probabilities had zero ordering
violations; Brier differences versus independent models varied by horizon. All
results are synthetic. No customer-level conformal guarantee, arbitrary unseen-
configuration generalization, or real-world accuracy is established. See
PHASE3D_REPORT and PHASE3D_EVIDENCE for denominators, slices, paired uncertainty,
candidate identities and limitations.

## Phase 4 serving boundary

The backend loads the unchanged standalone XGBoost, separate interval-associated
point model and coherent service-probability model after verifying trusted file
hashes and metadata. SQLite aggregate snapshots and historical analytics are
operational records, not training or validation data. The API's restricted Y15
prediction is not an unrestricted wait. Synthetic demo locations are labeled as
such, and no real-world accuracy follows from the synthetic research results.
The nominal interval has nonempty-queue undercoverage; the survival model does
not treat abandonment as a competing event. Operator tokens control ingestion
and analytics only and do not confer per-user accountability. No model fitting,
recalibration or artifact replacement occurred in Phase 4.
