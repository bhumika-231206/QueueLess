# QueueLess

**Know before you go.** A queue intelligence research prototype that pairs
timestamped crowd measurements with clearly bounded current-arrival predictions.

QueueLess explores a practical question: can mathematical queue models, machine
learning, or a hybrid better estimate a customer's wait? It connects a
reproducible discrete-event simulator and frozen synthetic research to a
FastAPI service, SQLite operational snapshots, and a responsive React UI.
It has **no live queue feed or demonstrated real-world accuracy**.

![QueueLess landing page, clearly labeled research prototype](docs/images/landing.png)

## What works today

- **Customer view:** discover API-provided locations; inspect measured queue
  length, counter state, timestamp, source, freshness and missing fields.
- **Explicit current-arrival estimate:** request standalone XGBoost **Y15**, the
  expected waiting time restricted to 15 minutes. It is not an unrestricted
  wait or a future queue forecast.
- **Separate uncertainty:** an interval belongs to its own point model. Ordered
  5/15/30-minute service-start probabilities are shown only when valid and
  compatible with the standalone point under a necessary feasibility check.
- **Local operator view:** authorized, observation-weighted aggregate trends;
  synthetic and real sources stay separate. The shared-token mechanism is for
  local demonstration, not production per-user authentication.
- **Research transparency:** reproducible reports include weak results,
  uncertainty limits, and a predeclared protected test evaluation.

| Customer dashboard | Guarded prediction |
| --- | --- |
| ![Two fictional locations with timestamped synthetic queue counts](docs/images/dashboard.png) | ![Restricted Y15 estimate, separate interval and withheld inconsistent probabilities](docs/images/guarded-prediction.png) |

| Local operator analytics | Research evidence | Mobile dashboard |
| --- | --- | --- |
| ![Clearly labeled fictional aggregate history](docs/images/operator-analytics.png) | ![Synthetic research results and limitations](docs/images/research.png) | ![Responsive customer dashboard](docs/images/mobile-dashboard.png) |

These six approved screenshots show the fictional synthetic demonstration.
Original browser captures remain ignored under
`artifacts/frontend/screenshots/`.

## Architecture

```mermaid
flowchart LR
    UI[React and TypeScript] -->|same origin /api/v1| Proxy[Nginx]
    Proxy --> API[FastAPI]
    API --> Operations[Operational services]
    Operations --> SQLite[(SQLite snapshots)]
    API --> Inference[Verified frozen inference]
    Inference --> Models[(Trusted model files)]
    Research[QueueSim and offline research] --> Evidence[Versioned reports and evidence]
```

[Four detailed diagrams](docs/ARCHITECTURE_DIAGRAMS.md) cover the application,
simulation pipeline, inference guard and container network.

| Layer | Implemented technology |
| --- | --- |
| Simulation and data | Python 3.12, SimPy, NumPy, Pandas, PyArrow, SQLite |
| Research and inference | Scikit-learn, XGBoost, SciPy, frozen SHA-256 identities |
| API | FastAPI, Pydantic, Uvicorn, standard-library `sqlite3` |
| Frontend | React 19, TypeScript, Vite, Tailwind CSS 4, React Router, TanStack Query, Recharts |
| Verification | Pytest, Ruff, Vitest, Playwright Chromium, Docker Compose, local hash locks |

## Research: measured only in simulation

QueueSim generated **97,238 synthetic observations** across **700 independent
runs**, **35 configurations**, and seven scenario families. Whole simulation
runs were assigned to training (55,639 arrivals), validation (9,112),
in-distribution test (9,099) and held-configuration out-of-distribution test
(23,388). Training-only fitting and validation selection preceded the frozen
Phase 3D test protocol. The primary target, **Y15**, is wait restricted to 15
minutes among observations with sufficient follow-up and supported outcomes.
See the [dataset card](docs/DATASET_CARD.md) and
[evaluation protocol](docs/ML_PROTOCOL.md).

| Restricted Y15 MAE, minutes; scoreable synthetic arrivals | Validation | ID test | OOD test |
| --- | ---: | ---: | ---: |
| Queue-state historical mean with fallback | 0.6638 | 0.6266 | 1.0457 |
| Standalone XGBoost, preselected | **0.4892** | **0.5089** | **0.5605** |
| Random forest | 0.4858 | 0.4972 | 0.5547 |

ID has 8,623 scoreable Y15 arrivals; OOD has 22,181. Random forest had a
slightly lower validation MAE, but XGBoost remained preselected under the
declared 0.05-minute tie rule. Protected tests did not replace it. The frozen
primary XGBoost-minus-queue-state paired whole-run bootstrap comparison was
−0.1177 minutes [−0.1290, −0.1064] on ID and −0.4853
[−0.6512, −0.3340] on OOD. Both met the predeclared practical-improvement
criterion **within the tested synthetic configurations**. These results do
not establish accuracy at a real cafeteria or arbitrary new configuration.
Sources: [Phase 3B](docs/PHASE3B_REPORT.md),
[Phase 3D](docs/PHASE3D_REPORT.md),
[frozen evidence](docs/PHASE3D_EVIDENCE.json).

The residual hybrids did **not** improve standalone XGBoost validation MAE:
workload + residual XGBoost reached 0.4928 minutes and queue-state + residual
XGBoost 0.4917 versus 0.4892 standalone. The queue-state hybrid did reduce
raw clipping from 32.54% to 24.50%. The separate nominal 90% interval covered
89.94% of scoreable validation arrivals, 89.63% ID and 87.84% OOD, with
material undercoverage for nonempty queues. Its bounds do not belong to the
standalone model. Source: [Phase 3C](docs/PHASE3C_REPORT.md) and
[model card](docs/MODEL_CARD.md).

Ordered service-start probabilities removed 3,256 validation horizon-order
violations, but independent point and probability models can still disagree.
On **2,946 of 9,112 validation inputs**, the standalone point violated
necessary feasibility bounds implied by the service probabilities. The API
withholds those probabilities with a reason and leaves both frozen point
predictions unchanged. Guarded availability does **not** prove calibration or
accuracy. Source: [consistency audit](docs/CROSS_MODEL_CONSISTENCY.md).

## Run the local synthetic demo

Requires Linux x86-64 Docker/Compose and a **trusted offline copy of the eight
frozen serving files**. A fresh Git checkout cannot serve inference without
that bundle. Verify its archive SHA-256 and individual hashes against the
tracked [serving manifest](configs/deployment/serving_artifacts_v1.json) before
any joblib deserialization. The local Phase 6C archive is 130,658 bytes with
SHA-256 `9bf6f07cf0ab74c4a1c48d5cc6ebaeec043d6744dc7197f8e2083d8fdec7313b`;
it is ignored by Git and has no public distribution channel.
The [local release receipt](docs/SERVING_BUNDLE_RELEASE_RECEIPT.json) records
its eight-file inventory. A future GitHub Release asset requires a separate
model-distribution rights review and upload approval.

After setting up the existing Windows Python 3.12 virtual environment and
obtaining the trusted archive, run from the repository root:

```powershell
Get-FileHash C:\trusted\queueless-serving-v1.zip -Algorithm SHA256
& .\.venv\Scripts\python.exe tools\release_bundle.py provision --archive C:\trusted\queueless-serving-v1.zip --destination artifacts\deployment\phase6a_v1
& .\.venv\Scripts\python.exe tools\provision_deployment_artifacts.py verify
docker compose -f compose.yaml -f compose.demo.yaml build
docker compose -f compose.yaml -f compose.demo.yaml run --rm --no-deps backend python -m queueless.storage --database /var/lib/queueless/queueless.sqlite3 init
docker compose -f compose.yaml -f compose.demo.yaml run --rm --no-deps backend python -m queueless.storage --database /var/lib/queueless/queueless.sqlite3 seed-demo
docker compose -f compose.yaml -f compose.demo.yaml up -d --no-build
curl.exe --noproxy '*' http://127.0.0.1:8080/api/v1/ready
```

Open `http://127.0.0.1:8080/`. The optional 20-snapshot fictional history
has a separate explicit seed command. The public-local profile has no operator
credential; ingestion and analytics return 403. Stop without deleting SQLite
using `docker compose -f compose.yaml -f compose.demo.yaml down`.
[Complete startup and safe operator instructions](docs/DEMO_GUIDE.md) include
the opt-in history, restart and integrity checks.

## Verify and reproduce

The local Phase 6D release candidate passed **373 backend tests**, **41
frontend unit tests**, and **13 Chromium workflow executions** (six original
browser-harness runs, five public-container runs, two separate local-operator
runs). An isolated checkout also passed **365 artifact-free backend tests**
before trusted model provisioning. The
[Phase 6D report](docs/PHASE6D_REPORT.md) records exact results and release
limits; [Phase 6C evidence](docs/PHASE6C_REPORT.md) covers container behavior.
Public and trusted
[CI workflows](docs/CI_CD.md) are configured, but **have not run on GitHub**.
The trusted workflow requires a protected runner and offline model/dataset
store. Windows and Linux dependency locks are platform-specific; the
[reproducibility notes](docs/DEPLOYMENT.md) describe their verified scope.

- [API contract](docs/API.md) · [architecture](docs/ARCHITECTURE.md) ·
  [model card](docs/MODEL_CARD.md) · [full research report](docs/PHASE3D_REPORT.md)
- [Frontend setup](frontend/README.md) · [dataset pipeline](docs/DATASET_PIPELINE.md) ·
  [simulation design](docs/SIMULATION_DESIGN.md) · [release checklist](docs/RELEASE_CHECKLIST.md)

## Limits and next work

All reported predictive scores are **synthetic**. There is no real-world
validation, live data feed, future-state forecast, visit-time recommendation,
or individual wait guarantee. Abandonment is not simulated as a competing
event. The interval has conditional undercoverage, and the probability guard
is only a necessary consistency check. Public deployment additionally needs
trusted artifact distribution, TLS, per-user identity and audit, distributed
rate limiting, database backup/retention and a permissioned campus pilot.

Original source code and written project documentation are under the
[MIT License](LICENSE), copyright 2026 Bhumika Gupta. The six screenshots
are approved for display in this repository; model binaries and the synthetic
dataset require separate distribution decisions. See the
[attribution review](docs/LICENSE_REVIEW.md).

## Publication research provenance

The publication clone has privacy-sanitized Git history. Frozen scientific receipts retain their original revision IDs; see the [research provenance bridge](docs/RESEARCH_PROVENANCE.md) and [17-commit revision map](docs/RESEARCH_REVISION_MAP.json). Trusted model binaries and research datasets are provisioned separately.
