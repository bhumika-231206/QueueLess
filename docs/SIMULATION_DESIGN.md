# QueueLess QueueSim discrete-event simulation design

## Phase boundary

Phase 1A established the contracts. Phase 1B now implements the SimPy behavior below,
except explicitly deferred extensions such as patience/abandonment and interrupted
service. NumPy 2.5.5 and SimPy 4.1.2 are installed. Bounded in-memory validation has
run; no bulk research dataset exists. Defaults are synthetic, not calibrated data.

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

Phase 1B's make_scenario factory provides overridable synthetic defaults (below).
Use comparable service assumptions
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

Execution uses a configured master seed and NumPy SeedSequence to derive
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

## Phase 1B validation gates

Event ordering, FIFO invariants, worker-state transitions, zero demand, warm-up,
censor/drain boundaries, deterministic replay, and independent runs now have tests.
The analytical/distribution validation passed its predeclared criteria; see
[SIMULATION_VALIDATION](SIMULATION_VALIDATION.md). This does not authorize bulk
research dataset generation. Abandonment remains a separately scoped extension.

## Implemented defaults and execution details

Default horizon: 14,400 seconds; three configured counters; exponential service mean
180 seconds; warm-up zero; CENSOR closing. Factories accept counter count, duration,
service distribution/mean, lognormal CV, warm-up, and closing/drain overrides. All
seven profiles are dispatched through make_scenario(ScenarioKind). Explicit custom
rates remain available through the existing SimulationScenario contract.

| Profile | Arrivals/hour | Staffing |
| --- | --- | --- |
| Quiet afternoon | 15 | Three operational |
| Normal weekday | 30 | Three operational |
| Lunch rush | 30; 90 in minutes 60-120; 30 | Three operational |
| Understaffing | 45 | Last configured counter initially unavailable |
| Counter breakdown | 45 | Counter 1 withdrawal requested at minute 90; recovery at 120 |
| Arrival burst | 30; 120 in minutes 90-100; 30 | Three operational |
| Weekend | 15, 30, 45, 15 in successive hours | Three operational |

Intervals scale as fractions when the horizon changes. Nominal service capacity is
20/hour/counter, or 60/hour with three counters; overload periods are intentional
transient stress tests, not stationary M/M/c benchmarks.

Arrival generation samples exponential spacings separately within each constant-rate
segment. A candidate at/beyond its segment end is discarded and a new draw starts
at the next segment boundary; zero-rate segments draw nothing. No old-rate spacing
continues unchanged into a new rate. This uses independent Poisson increments.

The engine drives a SimPy Environment using public processes, timeouts, peek, and
step. Producers publish notifications; the reducer batches a timestamp before
applying the documented ordering. Newly scheduled positive-duration services cannot
finish in the current batch. At closing/cap the reducer processes same-time
completions and dispatch before snapshot, consistent with schema semantics.

Availability events remain restricted by the existing contract to before closing.
During drain, final availability/pending-withdrawal state carries forward; recovery
after closing requires a future explicit contract extension. All-unavailable drain
terminates at its cap and preserves unfinished customers.

SeedSequence([master_seed, replication_index]).spawn(2) assigns arrivals then service.
Four generated uint32 words form each recorded 128-bit seed, least-significant word
first; separate explicit PCG64 generators consume those seeds. Run IDs hash scenario
fingerprint, master seed, replication, and UTC origin; observation IDs append admission
sequence. This supports replay in the tested locked environment, not unverified
cross-platform/NumPy-version equivalence. Arbitrary injected test samplers/schedules
are marked in provenance but are not included in the scenario fingerprint.

Summary mode avoids retained event traces and returned observations; each observation
is still constructed/validated once before release. Raw customer state and exact
percentiles remain O(arrivals) memory per run. Sequential replication summaries are
small; there is no bulk customer dataset export. Metadata execution time is wall
clock and intentionally excluded from deterministic replay comparisons.

## Phase 1C retention and data integration

`simulate(..., retain_events=False)` retains validated observations and metrics with
no event trace when summary_only is false. The default remains backward compatible.
This mode is tested against full retention using identical deterministic inputs.
The sequential dataset pipeline uses this mode; simulation still holds per-customer
state and exact quantiles, so this is not constant-memory streaming. Arrival/service
algorithms, scientific acceptance criteria and the observation contract are unchanged.
