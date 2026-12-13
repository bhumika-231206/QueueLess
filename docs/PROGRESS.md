# QueueLess progress

## 2026-12-13 — Phase 0

### Verified starting state

- Existing Windows workspace with initialized Git repository, branch `master`,
  no commits, and an untracked `.gitignore` containing `.venv/`.
- Existing isolated `.venv` uses Python 3.12.10 (64-bit); system site packages off.
- Initial installed distribution: pip 25.0.1. Initial `pip check` passed.
- Git 2.51.2.windows.1. No pre-existing application files or AGENTS.md found.
- User approved Phase 0 implementation and minimal dependency installation.

### Implementation

- Created the README, agent instructions, packaging/tool configuration, project
  plan, architecture documentation, minimal package, and editable-install smoke test.
- Preserved and extended `.gitignore` for caches, local secrets, data, and artifacts.
- Documented privacy, random seeds, independent research modules, future uncertainty
  and freshness support, and a future campus cafeteria pilot.
- Installed the project in editable mode in the original `.venv`, together with
  pytest, Ruff, and their required dependencies. Phase 0 is complete.

### Actual installed versions

Inventory from `& .\.venv\Scripts\python.exe -m pip list --format=json`:

| Distribution | Version | Role |
| --- | --- | --- |
| queueless | 0.1.0 | Local editable package |
| pytest | 9.2.0 | Test runner |
| ruff | 0.17.7 | Linter and formatter |
| colorama | 0.4.6 | pytest dependency on Windows |
| iniconfig | 2.3.1 | pytest dependency |
| packaging | 26.4 | pytest dependency |
| pluggy | 1.7.0 | pytest dependency |
| Pygments | 2.21.0 | pytest dependency |
| pip | 25.0.1 | Pre-existing installer, unchanged |

The isolated build used setuptools 80.10.2, confirmed by the installed package's
WHEEL metadata (`Generator: setuptools (80.10.2)`). Setuptools is a build dependency,
not a persistent runtime distribution in `.venv`. Python remains 3.12.10.

### Verification outcomes

Commands ran from the workspace root using the existing environment:

| Command | Actual outcome |
| --- | --- |
| `& .\.venv\Scripts\python.exe -m pip install -e ".[dev]"` | Successful editable installation on approved retry |
| `& .\.venv\Scripts\python.exe -m pip check` | No broken requirements found |
| `& .\.venv\Scripts\python.exe -m pytest` | Final run: 1 passed in 0.02s; no warnings |
| `& .\.venv\Scripts\python.exe -m ruff check .` | Final run: All checks passed |
| `& .\.venv\Scripts\python.exe -m ruff format --check .` | Final run: exit 0; 7 files already formatted |
| `git check-ignore -v .venv/Scripts/python.exe` | Ignored by .gitignore line 1 |
| `git status --short --untracked-files=all` | Nine intended project files untracked; nothing staged |
| `git diff --check` | Exit 0; no tracked diff because repository has no commits/tracked files |

Additional ignore checks confirmed pytest/Ruff caches and generated egg-info are
ignored. File review checked phase boundaries, module independence, documentation
links, and consistency of configuration and setup commands. The smoke test verifies
editable import location and installed metadata only, not ML or API behavior.

### Encountered issues and resolutions

- The first pip installation failed with permission denied on a temporary build
  tracker. An approved retry outside the sandbox succeeded. Pip also reported
  temporary cleanup warnings under the user's external Temp directory; those
  external paths were not removed as part of this project task.
- The initial pytest run passed but emitted a cache permission warning. The initial
  Ruff format check exited 1 because it could not access the failed temporary
  pytest cache directory. An approved, path-checked removal of that generated
  workspace directory and rerun outside the sandbox produced clean passes.
- No project blocker remains. Sandbox cache restrictions may recur in future tool
  sessions; they are recorded separately from application test failures.

### Scope and next steps

No simulator, datasets, models, API, frontend, or experimental results exist.
No Node.js, Codespaces, paid APIs, commits, or pushes were used.
Future work requires Phase 1 approval. Before experiments, establish reproducible
dependency resolution; the Phase 0 version ranges are not a lockfile.

Recommended next task: approve Phase 1 data contracts and simulation design, then
introduce only the dependencies needed for those components. No experimental
performance, uncertainty calibration, or real-world validation has been measured.
