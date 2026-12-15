# QueueLess architecture diagrams

These diagrams describe implemented components as of Phase 6D. Research and
serving are separate; the UI does not fabricate live queue measurements.

## Application

```mermaid
flowchart LR
    Visitor[Customer browser] --> React[React and TypeScript UI]
    Operator[Local operator browser] --> React
    React -->|same origin /api/v1| Nginx[Nginx]
    Nginx --> FastAPI[FastAPI v1]
    FastAPI --> Operations[Operational services]
    Operations --> SQLite[(SQLite snapshots)]
    FastAPI --> Inference[Verified inference adapter]
    Inference --> Models[(Frozen serving artifacts)]
    FastAPI --> Analytics[Bounded historical analytics]
    Analytics --> SQLite
```

## Simulation and research

```mermaid
flowchart LR
    Config[Versioned scenarios and seeds] --> QueueSim[QueueSim discrete events]
    QueueSim --> Records[Validated synthetic observations]
    Records --> Manifest[Versioned manifest and checksums]
    Manifest --> Splits[Whole run train validation ID OOD splits]
    Splits --> Train[Training only model fitting]
    Train --> Dev[Validation selection]
    Dev --> Freeze[Frozen Phase 3D protocol and candidate]
    Splits --> Tests[Protected ID and OOD evaluation]
    Freeze --> Tests
    Tests --> Evidence[Reports evidence and model card]
```

## Current arrival inference and serving guard

```mermaid
flowchart LR
    State[Arrival timestamp queue and counter state] --> Features[Arrival only feature transformer]
    Features --> XGB[Standalone XGBoost restricted Y15]
    Features --> Interval[Separate interval point and bounds]
    Features --> Survival[Coherent service start probabilities]
    XGB --> Guard[Necessary Y15 probability feasibility check]
    Interval --> Guard
    Survival --> Guard
    Guard --> Response[Point estimates and interval unchanged]
    Guard -->|compatible| Available[Show probabilities]
    Guard -->|incompatible or invalid| Withheld[Withhold probabilities with reason]
    Available --> Response
    Withheld --> Response
```

The standalone point controls customer probability availability. The separate
interval point receives its own consistency status; its interval never bounds
the standalone estimate. The guard is a presentation safeguard, not an accuracy
or calibration guarantee.

## Local container profile

```mermaid
flowchart LR
    Browser[Local browser] -->|127.0.0.1:8080| Frontend[Nginx static React]
    Frontend -->|private Docker network| Backend[Non root FastAPI]
    Backend --> DB[(Persistent SQLite volume)]
    Models[(Read only trusted model mount)] --> Backend
    Operator[Local operator browser] --> OperatorUI[Separate operator Compose frontend]
    OperatorUI --> OperatorAPI[Separate operator Compose backend]
    OperatorAPI --> OperatorVolume[(Separate SQLite volume)]
```

The public-local demo has no operator token. Its backend has no published port
and only joins the internal network. The operator profile is a separate local
Compose project for test-only credentials; it is not public authentication.
