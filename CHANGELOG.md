# Changelog

QueueLess has no published release or public deployment. This log groups the
verified local development phases; it is not a claim of hosted CI success.

## Unreleased — portfolio release preparation

- Prepared a concise research-backed README, architecture diagrams, selected
  losslessly optimized screenshots and a release checklist. Six screenshot
  copies were approved and narrowly unignored; they remain untracked and
  un-staged until a separately approved commit.
- Inventoried direct dependency licenses and reviewed tracked Git history for
  likely secrets and generated binary inclusion. Added the owner-approved MIT
  source license; model and dataset distribution terms remain separate.

## Phase 6C — local synthetic demonstration

- Added a loopback-only Docker demo and a separate local operator profile.
- Added explicitly fictional, opt-in aggregate history, preserving the fixed
  two-snapshot prediction demo.
- Added deterministic local transport and SHA-256 verification for the eight
  frozen serving files. Fixed Nginx JavaScript MIME handling after a browser
  test exposed it.

## Phase 6B — verification boundaries

- Added artifact-free public CI configuration and a separate manual trusted
  workflow. GitHub-hosted execution remains unverified.
- Classified frozen-model tests, added hash-first trusted provisioning and
  made the Playwright harness work with Windows and Linux Python paths.

## Phases 1–5 — research and application

- Built typed queue contracts, QueueSim, versioned synthetic dataset pipeline
  and leakage-safe scientific evaluation.
- Compared mathematical baselines, standalone ML and residual hybrids; froze
  the Phase 3D ID/OOD evaluation. Neither hybrid improved standalone XGBoost
  validation MAE.
- Added FastAPI/SQLite services, verified frozen inference and a responsive
  React customer, operator and research experience. The approved serving guard
  withholds incompatible service probabilities without changing model outputs.

See `docs/PROGRESS.md` for commands, measured results and failures by phase.
