# QueueLess development instructions

QueueLess — Know before you go.

## Scope and environment

- Implement only the phase explicitly authorized by the user. Phase 3D final
  evaluation is complete under its frozen protocol; standalone XGBoost remains the
  preselected candidate. Do not use final ID/OOD results for further fitting,
  tuning, recalibration or candidate replacement.
- Work in the existing Windows workspace and preserve the existing `.venv`.
- Run Python through `& .\.venv\Scripts\python.exe`; do not use global Python.
- Do not use GitHub Codespaces or paid APIs, generate unapproved datasets, train unapproved models, or implement abandonment simulation. Phase 6A authorizes local containers, trusted artifact staging and the approved consistency guard; do not seed demo data at normal startup. Keep research data and artifacts frozen. The Prompt #033B serving guard withholds probabilities that conflict with standalone Y15; production security and trusted artifact distribution still block public release.
- Small in-memory simulation runs and replication-summary evidence are authorized
  for demonstration and scientific validation, not bulk research data collection.
- Do not commit or push without user authorization. Never commit credentials,
  personal observations, generated datasets, or large model artifacts.
- Add dependencies only when an approved phase requires them. Record actual
  installed versions and explain architectural changes.
- Phase 6B public CI runs only artifact-free tests. Keep every frozen-model
  test marked `frozen_artifacts` and run all tests in the separate trusted
  profile after pinned file verification. Never expose offline model or dataset
  stores to pull-request jobs, upload their binaries, or claim hosted CI passed
  without an actual run.
- Phase 6C local demonstration uses the explicit synthetic-only Compose
  override. Keep its operator token empty, backend network internal, model
  mount read-only and SQLite initialization/seeding opt-in. The separate local
  operator override is for test-only credentials and fictional analytics.
  Never confuse the optional demo history with research data or real records.

## Code and architecture

- Maintain a modular `src/queueless` package, typed functions, and explicit units.
- Keep simulation, statistical/queueing models, ML models, evaluation, and feature
  engineering independent of FastAPI, frontend code, and database implementations.
- Put reusable logic in the package, not notebooks. Separate offline training from
  online inference; reuse feature transformations across both.
- Prefer small, testable modules over premature services and abstractions.
- Ruff is a linter/formatter, not a static type checker.
- Keep contracts frozen and explicitly validated. Never silently repair invalid
  observations, coerce missing counts to zero, or conflate missingness with censoring.
- Observation schema 1.0.0 and fingerprint format queueless-config-v1 are versioned
  separately. Use canonical serialization and SHA-256, never persistent hash().

## Scientific integrity and privacy

- The Phase 6A serving guard applies necessary Y15/probability feasibility
  bounds with 1e-9 minute tolerance. Withhold service probabilities when they
  conflict with the standalone point or are invalid; preserve raw frozen
  predictions only in trusted offline diagnostics. Assess interval-point
  consistency independently. A passing guard is not accuracy or calibration.

- Never fabricate data, experiment results, benchmark improvements, or test passes.
- Clearly distinguish synthetic performance from real-world predictive performance.
- Future queue observations must not require names, phone numbers, facial
  identities, device identifiers, or other personally identifiable information.
- Use anonymous counts, staffing levels, and minimally precise event durations or
  time buckets. Evaluate re-identification risk, access, and retention before a pilot.
- Record dataset provenance, simulator/configuration versions, units, time zones,
  random seeds, package versions, split definitions, and model settings.
- Use explicit random generators and independent recorded seeds per simulation
  replication and stochastic model. Do not select seeds to improve results.
- Prevent temporal leakage; fit preprocessing only on training data and use only
  information available at prediction time.
- Keep abandonment separate from completed waits, right censoring, and unknown
  outcomes. Do not use abandonment duration as a completed waiting-time target.
- Current-arrival features cannot be reused as known future state for 15/30/60-minute
  forecasts. Respect measurement availability, not only the event timestamp.
- Distinguish configured, operational, busy, idle, and unavailable counters.
- Evaluate analytical baselines only within documented validity conditions.
- Prediction intervals, confidence calibration, freshness indicators, and a campus
  cafeteria pilot are future requirements, not implemented Phase 1C capabilities.
- Preserve the predeclared QueueSim validation seeds, replication counts, windows,
  and tolerances. Never reroll or loosen criteria to obtain a pass. Report failures.
- Use explicit same-time event ordering and validate queue/counter/conservation
  invariants. Keep nondeterministic execution metadata separate from replay results.
- Use the Windows/Python 3.12 hash lock for this environment. Do not claim Linux or
  cross-platform reproducibility without validating it.

## Verification and progress

- Run the smoke test, Ruff lint/format checks, `pip check`, and Git diff checks
  after relevant changes. Keep tests proportional to the implemented behavior.
- Update `docs/PROGRESS.md` with actual commands, outcomes, blockers, and next steps.
- Mark incomplete work honestly. Separate inspected, implemented, and planned work.
- Review Git status and ignore behavior before proposing a commit. Ignore rules
  are not a substitute for reviewing changes for secrets.

- Follow frozen configs/analysis/phase2_v1.json; no test-outcome EDA.
- Preserve the research_v1 bundle and its original generation metadata.
- Follow configs/evaluation/phase3a_v1.json. Fit learned baseline quantities on
  training only; evaluate training and validation separately. Never inspect ID/OOD
  outcomes before Phase 3D.
