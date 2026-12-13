# QueueLess development instructions

QueueLess — Know before you go.

## Scope and environment

- Implement only the phase explicitly authorized by the user. Current approval is
  Phase 0: documentation, packaging, development tooling, and one smoke test.
- Work in the existing Windows workspace and preserve the existing `.venv`.
- Run Python through `& .\.venv\Scripts\python.exe`; do not use global Python.
- Do not install Node.js, use GitHub Codespaces or paid APIs, generate datasets,
  train models, or implement Phase 1 under Phase 0 approval.
- Do not commit or push without user authorization. Never commit credentials,
  personal observations, generated datasets, or large model artifacts.
- Add dependencies only when an approved phase requires them. Record actual
  installed versions and explain architectural changes.

## Code and architecture

- Maintain a modular `src/queueless` package, typed functions, and explicit units.
- Keep simulation, statistical/queueing models, ML models, evaluation, and feature
  engineering independent of FastAPI, frontend code, and database implementations.
- Put reusable logic in the package, not notebooks. Separate offline training from
  online inference; reuse feature transformations across both.
- Prefer small, testable modules over premature services and abstractions.
- Ruff is a linter/formatter, not a static type checker.

## Scientific integrity and privacy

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
- Evaluate analytical baselines only within documented validity conditions.
- Prediction intervals, confidence calibration, freshness indicators, and a campus
  cafeteria pilot are future requirements, not implemented Phase 0 capabilities.

## Verification and progress

- Run the smoke test, Ruff lint/format checks, `pip check`, and Git diff checks
  after relevant changes. Keep tests proportional to the implemented behavior.
- Update `docs/PROGRESS.md` with actual commands, outcomes, blockers, and next steps.
- Mark incomplete work honestly. Separate inspected, implemented, and planned work.
- Review Git status and ignore behavior before proposing a commit. Ignore rules
  are not a substitute for reviewing changes for secrets.
