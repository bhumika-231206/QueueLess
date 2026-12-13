# QueueLess future discrete-event simulation design

## Phase boundary

Phase 1A implements contracts and validation only. This document specifies future
SimPy behavior; no engine, sampling, generated datasets, or experiment results exist.
SimPy and NumPy are not installed for Phase 1A. Scenario kinds label configurable
experiments; no calibrated preset rates or service distributions are claimed.

## Scenario families

| Kind | Intended experiment |
| --- | --- |
| NORMAL_WEEKDAY | Moderate piecewise demand across an operating day |
| LUNCH_RUSH | Elevated demand over a sustained midday interval |
| QUIET_AFTERNOON | Low demand, idle capacity, and optional zero-rate segments |
| ARRIVAL_BURST | Short intervals of high arrival intensity |
| COUNTER_BREAKDOWN | Requested counter outage and recovery events |
| UNDERSTAFFING | Fewer initially operational counters or scheduled reductions |
| WEEKEND | A separately specified demand profile |

Scenario labels do not impose numerical defaults. Use comparable service assumptions
and demand seeds when comparisons require pairing, and document that pairing.
Batch/group arrivals, priority queues, balking, interrupted service, and patience
models require future explicit extensions; an intensity burst is not a batch model.

## Arrival process

Use a nonhomogeneous Poisson process with piecewise-constant intensity. Segments are
ordered, contiguous, cover [0, duration_seconds), and specify arrivals/minute. Zero
intensity means no arrivals in that segment. Convert intensity to per-second units
before sampling. At a rate boundary, stop using the old rate; sample within each
segment or use an equivalent integrated-hazard construction. Do not carry an old-rate
exponential time across a boundary unchanged. Arrivals at closing are not admitted.

Poisson assumptions exclude correlated groups, timetable-driven synchronized arrivals,
and feedback from recommendations. Evaluate alternative processes in future research;
do not present the baseline as a measured description of cafeteria demand.

## Service distributions

Each configured counter has a strictly positive finite arithmetic mean in seconds.
Planned choices:

- Exponential: analytical M/M/c reference under otherwise compatible assumptions.
- Deterministic: controlled variability contrast.
- Lognormal: positive, skewed service times with arithmetic mean m and positive
  coefficient of variation cv. Future sampling uses sigma^2 = log(1 + cv^2) and
  mu = log(m) - sigma^2 / 2 for the underlying normal distribution.

Only lognormal accepts a coefficient_of_variation; other distributions reject unused
shape parameters. Nonpositive numerical samples must trigger an explicit numerical
policy/error, not silent clipping. Homogeneous-counter M/M/c formulas are invalid
for arbitrary heterogeneous counter distributions; document baseline applicability.

## FIFO dispatch and counter states

Use one shared FIFO queue and named counter workers under a public SimPy event/store
interface. Do not mutate private Resource capacity internals to implement staffing.
Queue order is arrival instant followed by a deterministic admission sequence. For
simultaneous idle counters, configured tuple order supplies a stable assignment rule.
The arriving customer's queue-length feature is captured immediately before admission
and excludes customers already in service. Counter measurements use the same instant.

Configured counters are all physical counters. Operational counters are busy or idle;
unavailable counters cannot accept work. Busy <= operational <= configured. Unknown
real measurements remain None. Initial workers begin idle or unavailable according
to their configuration; all queues begin empty in the initial design.

Availability events request a state change. Initial outage behavior is non-preemptive:
a busy counter finishes its current customer and only then becomes unavailable. It
remains busy and operational until completion. A recovery before completion cancels
pending withdrawal. This models withdrawal from accepting new work, not equipment
failure that interrupts an ongoing service. Preemptive outages and resumption will
need separate states/contracts and tests before use.

At a common event time, the future coordinator must process completions, availability
requests, dispatch of existing waiters, and then arrivals in that order. Admissions
are disabled at closing before processing arrivals. A same-time withdrawal prevents
new service assignments; existing FIFO waiters are dispatched before new arrivals.
This ordering is part of reproducibility and must receive engine-level tests.

## Warm-up and observation cohort

warmup_seconds is in [0, duration_seconds). A finite operating day that intentionally
starts empty may use zero warm-up; discarding opening behavior is not automatically
appropriate. For a steady-regime experiment, choose warm-up from diagnostics and
document it, rather than assuming a universal duration.

Warm-up customers participate fully and may still occupy counters or queues at the
measurement boundary. Define the evaluation cohort by arrivals in [warmup, closing);
preserve raw observations and provenance so filtering is explicit and auditable.
Do not restart the queue at the warm-up boundary or exclude customers just because
they finish after the measurement boundary.

## Closing and censoring

- CENSOR: stop admissions at closing, process completions and already-queued
  assignments at that instant according to the tie policy, then record unfinished
  states at closing. Confirmed waiters have right-censored waiting time; customers
  in service have known wait and right-censored service time.
- DRAIN: stop admissions at closing but continue accepted work until empty or
  max_drain_seconds elapses. At the cap, process same-time completions first and
  retain unresolved observations with OBSERVATION_CUTOFF. A bounded horizon prevents
  an endless drain when all counters remain unavailable.

Run end is closing for CENSOR and between closing and the drain cap for DRAIN. A
closing snapshot may be stored with reason CLOSING; avoid duplicate observation IDs
if separately retaining snapshots and final records. The initial dataset contract
expects one row per observation, not an event-snapshot log.

SimPy's numeric `run(until=...)` excludes events scheduled exactly at that time, so
the engine must implement the stated boundary policy explicitly using public event
control. Contract validation does not yet prove these engine dynamics.
Reference: [SimPy environment control](https://simpy.readthedocs.io/en/latest/topical_guides/environments.html).

## Abandonment and future patience models

The observation contract supports ABANDONED with a queue-exit timestamp and no service
timestamps. Time until abandonment is a competing outcome, not a completed wait for
service and not automatically independent censoring. UNKNOWN indicates absent evidence
and is distinct from both abandonment and confirmed right censoring.

A later patience extension can assign a positive patience draw from a separately
seeded stream and race service admission against patience expiry. Specify distribution,
dependence on observed conditions, and tie precedence before implementation. If service
starts exactly at expiry, a documented policy must decide the outcome and cancel the
losing event. No patience draws, abandonment events, or queue-removal engine logic are
implemented in Phase 1A. Completed-only evaluation must disclose selection bias.

## Seeds and independent replications

Future execution uses a configured master seed and NumPy SeedSequence to derive
recorded replication and stream seeds. Do not seed from Python hash(), wall-clock time,
process ID, or task completion order. Derive child assignments in a deterministic,
versioned ordering and persist the manifest; record the actual generator algorithm.
Separate arrivals and service streams, with extra streams for later patience/failures.
Never use shared global random state. Seed zero is valid; seeds fit in 128 bits.

Each replication receives a fresh SimPy environment, empty state, independent child
streams, and a unique run ID. The collection validator rejects duplicated replication
keys and any stream seed reuse within a scenario. Across scenarios, deliberate common
random numbers are permitted for paired comparisons, but must not be described as
independent replications. Unique seeds alone do not prove statistical independence.

Preserve master/child seeds, strategy, replication index, generator/library versions,
code revision/dirty status, configuration fingerprint, Python version, and actual
execution time. The simulated calendar origin is separate from wall-clock execution.
Before experiments, add a reproducible dependency lock and record hardware/thread
settings where they affect numerical reproducibility. Seeds alone do not promise
bitwise equivalence across library/platform changes.

## Configuration fingerprints

`SimulationScenario.configuration_fingerprint()` produces SHA-256 over versioned
canonical UTF-8 JSON. It includes all nested configuration and identifiers, sorted
object keys, stable tuple ordering, compact separators, and integral-float
normalization. No Python built-in hash() is used. Run validation recomputes this
fingerprint and compares it with the manifest. It does not replace code revision,
seed metadata, future dataset content checksums, or proof of successful execution.

## Forecasting and evaluation safeguards

Current-arrival prediction uses state known at arrival. Forecasts 15, 30, or 60 minutes
ahead use only information available at their earlier origin, known future plans,
and independently predicted state. Actual future queue lengths/counter availability,
future service completions, sampled service requirements, and latent simulator
parameters cannot become earlier predictors. The Phase 1A extractor supports only
the current-arrival task and rejects other origins. No forecasting models exist.

Use temporal splits, independent/held-out replications and scenario families, identical
evaluation cohorts, and training-only feature fitting. Report MAE/RMSE and tail errors
for appropriate known targets alongside outcome/censoring rates; do not hide abandoned
or incomplete customers. Evaluate future prediction interval coverage/width and
calibration on separate windows, with freshness indicators and drift limitations.

Synthetic accuracy reflects selected assumptions, not actual campus performance.
The future cafeteria pilot needs operator permission, anonymous measurements,
appropriate timestamp precision, access/retention rules, and held-out future days.
Keep pilot results separate from simulator benchmarks. No pilot has been run.

## Phase 1B implementation gates

Implement and test event ordering, FIFO invariants, worker-state transitions,
zero-demand behavior, warm-up membership, censor/drain boundaries, deterministic
replay, and independent runs before generating research datasets. Decide exact
initial scenario parameters and sampling algorithm; install only then-needed NumPy
and SimPy versions. Abandonment simulation remains a separately scoped extension.
