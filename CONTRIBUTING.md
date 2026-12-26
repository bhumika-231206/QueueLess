# Contributing to QueueLess

Read [development instructions](AGENTS.md), [architecture](docs/ARCHITECTURE.md) and [CI design](docs/CI_CD.md) first. Open an issue describing the problem and acceptance criteria before substantial changes. Keep changes focused; run the artifact-free test profile documented in the repo.

Research integrity: keep the frozen ID/OOD split, synthetic dataset and preselected model unchanged unless a separately approved protocol authorizes a new study. Never commit datasets, model bundles, secrets, private observations or screenshots with personal data. Report test limitations honestly. Changes involving live data, deployment or frozen artifacts require explicit owner review.

For dependency proposals, preserve hash locks and use the documented lock tooling. Dependabot is limited to GitHub Actions updates; it does not automatically merge changes.
