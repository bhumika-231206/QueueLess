# Dependency reproducibility

## Verified environment

Windows x86-64, CPython 3.12.10. New runtime dependencies: NumPy 2.5.5 and SimPy
4.1.2. Setuptools 80.10.2 is now installed in the existing venv to support an editable
build without an unpinned isolated build environment. No environment was recreated.

`requirements/windows-py312.lock` pins all 12 third-party distributions, including
pytest/Ruff dependencies, pip, and setuptools, with SHA-256 hashes of actual downloaded
wheels. QueueLess itself remains a local editable project and is installed separately.
The lock contains platform-specific Windows wheels for NumPy, PyArrow and Ruff. The portable
dependency intent remains in pyproject.toml; do not use this lock as a Linux lock.

## Installation in the existing environment

Run from the repository root in PowerShell:

```powershell
& .\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements/windows-py312.lock
& .\.venv\Scripts\python.exe -m pip install -e . --no-deps --no-build-isolation
& .\.venv\Scripts\python.exe -m pip check
```

The first command obtains only exact hashed wheels. The second uses the pinned
setuptools already installed, avoiding uncontrolled build-isolation downloads.
Existing unrelated packages are not removed by these commands; compare `pip list`
with the recorded inventory when reproducing an experiment.

## Lock generation and verification

The implementation downloaded explicit versions with `pip download --only-binary=:all:`
into ignored `.dependency_wheels/`. `tools/lock_dependencies.py` reads wheel metadata,
checks for duplicate distributions, computes SHA-256 hashes, and writes the lock.
The cache is not committed. Regeneration requires the intended exact-version wheels;
the helper is not a dependency resolver and does not silently update versions.

Validation executed:

```powershell
& .\.venv\Scripts\python.exe -m pip install --no-index --find-links .dependency_wheels --require-hashes --ignore-installed --dry-run -r requirements/windows-py312.lock
```

This checked all wheel candidates/hashes even when their packages were already
installed. The actual locked install added setuptools; existing pinned distributions
were already present. Editable reinstall succeeded with no dependency resolution.
Restricted pip attempts encountered temporary-file/network access errors; approved
outside-sandbox retries completed required downloads/builds. Temporary cleanup
warnings outside the project are documented, not treated as test failures.

## Portability limits

Engine code uses public Python/NumPy/SimPy interfaces, portable pathlib paths, UTC
timestamps, and no Windows-specific runtime API. Linux deployment still needs its own
resolved wheel hashes, installation validation, and deterministic/statistical checks.
No Linux run, cross-platform reproducibility, or bitwise equivalence across NumPy
versions is claimed. Exact hashes improve artifact reproducibility; they do not
replace code revision, seed strategy, configuration fingerprint, or platform records.

## Phase 1C addition

PyArrow 26.0.1 (CPython 3.12 Windows x86-64 wheel) is the sole new distribution.
The optional `datasets` extra expresses portable intent (`pyarrow>=18,<27`); the
verified lock selects the exact tested artifact. No pandas or timezone package is
required: UTC decoding uses standard-library integer-microsecond conversion.
All other installed versions are unchanged. The lock was regenerated from actual
wheel SHA-256 hashes and verified with the `--ignore-installed --dry-run` command
above; editable reinstall used `--no-deps --no-build-isolation`.

## Phase 2 analysis environment

The original dataset generation metadata is unchanged. Analysis uses a separate
62-distribution Windows/CPython 3.12 hash lock. The resolver retained the prior
NumPy/PyArrow and tooling pins and selected Pandas 2.3.3 for Lifelines compatibility.
No JupyterLab or Seaborn is installed. All versions and wheel hashes are in the lock;
EDA_EVIDENCE records the actual installed environment. Exact dataset-generation replay
requires the historical Phase 1 environment, not this expanded analysis environment.

| Direct analysis dependency | Installed version |
| --- | --- |
| pandas | 2.3.3 |
| matplotlib | 3.11.2 |
| scipy | 1.18.1 |
| lifelines | 0.30.3 |
| nbformat | 5.11.1 |
| nbclient | 0.11.0 |
| ipykernel | 7.4.0 |

Resolve/download wheels before installation, regenerate with tools/lock_dependencies.py,
install with --require-hashes and verify with --ignore-installed --dry-run. Existing
package versions were constrained during resolution; no silent upgrade was accepted.
The lock is Windows-specific; Linux and cross-version reproducibility remain unverified.

## Phase 3B ML environment

The constrained binary resolver accepted scikit-learn 1.10.0 and XGBoost 3.4.1 with
all existing version pins retained. Five packages were added: scikit-learn 1.10.0,
XGBoost 3.4.1, joblib 1.6.0, threadpoolctl 3.8.0 and cloudpickle 3.1.3 (required by
joblib). No GPU dependency or interpretability library was added. The Windows/Python
3.12 lock now contains 67 distributions; the Git diff adds only those five pins.

Version-only constraints were derived into ignored artifacts for the resolver because
using a partially hashed constraints file enables pip's global hash mode before hashes
for new packages exist. Installation itself used the completed hash lock and local
binary wheel cache. Full --ignore-installed --dry-run hash verification passed;
editable metadata was refreshed with --no-deps --no-build-isolation and pip check passed.
Existing Pandas, SciPy, PyArrow, NumPy and psutil versions were preserved. Forest fits
use two threads but inference uses one thread to stabilize floating-point summation.
