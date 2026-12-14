# QueueLess Phase 3B model card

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
