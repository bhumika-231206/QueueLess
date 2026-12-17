# Phase 8B1 — Private static prediction fixtures

**Status:** implemented and verified locally on publication HEAD `d0d45fe`. Generated JSON remains ignored under `artifacts/portfolio/phase8b1/`. No frontend or frozen research files changed; no public output authorization or deployment occurred.

## Implementation

`tools/generate_portfolio_fixtures.py` defines one explicitly fictional arrival state for each of the seven existing scenario families. These are **curated examples**, not QueueSim observations, research dataset rows, real measurements or forecasts. Each item records a UTC arrival time, queue length, active and busy counters, scenario family and its versioned configuration fingerprint. `simulation_seed` is null because no simulation run generated these states.

The generator loads the three trusted frozen models only after the existing protocol, metadata and SHA-256 checks. It calls the existing `PredictionService` and API response mapper, retaining standalone XGBoost restricted Y15, the separate interval-associated point and its bounds, model identities, scientific limitations and the existing probability feasibility guard. A strict local schema check rejects wrong versions, families, provenance, model identities, altered limitations and inconsistent availability. Canonical UTF-8 JSON and SHA-256 produce a stable fixture and receipt. The receipt records exact input definitions, seven per-response hashes, all three model hashes, feature and protocol identities, source-file hashes, and the whole-fixture hash. Nondeterministic execution time is omitted.

| Local staged result | Actual value |
| --- | --- |
| Scenario families | 7 / 7 |
| Probability available / withheld | 1 / 6 |
| Withholding reason for all six | `standalone_point_incompatible` |
| Fixture bytes | 13,269 |
| Receipt bytes | 4,475 |
| Fixture SHA-256 | `054a9a89366ebdedeb24ef5f9869e2884baf1d2205ea3648054fa6d90c120135` |
| Receipt SHA-256 | `26c55ce94ab735a97ab2bb2c202d2eb20002c1110dc18768b85a3a0790384cc5` |

These seven outcomes are illustrative model outputs, not evaluation results. Most probability results being withheld is an honest consequence of the frozen models and guard for these chosen states. Withheld probabilities are `null`, not zero. No tuning or replacement was performed to change that count.

## Verification

- Repeated generation with `--verify` matched both staged files byte-for-byte.
- Four focused tests passed. They check input validity and seven-family coverage, deterministic receipt and guard semantics, exact API parity for an available and a withheld example, and rejection of tampered identity, provenance, availability and limitations. One existing Starlette/httpx deprecation warning was emitted.
- Ruff lint and format checks passed on the two new Python files.
- The local eight-file trusted serving archive verified against the tracked manifest: SHA-256 `9bf6f07cf0ab74c4a1c48d5cc6ebaeec043d6744dc7197f8e2083d8fdec7313b`.
- `.gitignore` excludes both staged JSON files via `/artifacts/`; no binary or dataset was copied into a public asset directory.
- `git diff --check` passed. No full regression suite was run in this focused stage.

## Boundaries and next stage

The fixtures contain hard-coded fictional input states and guarded outputs only. They do not include names, contact details, credentials, model binaries, research observations or operational records. The generator does not read protected outcome partitions. The fixture is not a statistical demonstration of scenario-family performance, and these inputs are not a representative sample.

**GO for Phase 8B2 implementation**, subject to keeping this staging directory private. **NO-GO for publishing the JSON** until the owner explicitly authorizes distribution of the derived outputs, the static bundle is scanned, and the source/third-party notice review in `PHASE8A_REPORT.md` is complete. The local full-stack application remains unchanged.
