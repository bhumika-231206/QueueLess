# QueueSim validation protocol

## Predeclared protocol — 2026-12-14

This section was written before executing the statistical benchmarks. Results will
be appended separately. All scenarios are synthetic; no real predictive accuracy is
claimed. No seed rerolling or tolerance changes are permitted to obtain a pass.

- Master seed: 20261214. Independent replication indices: 0 through 31 inclusive.
- NumPy SeedSequence entropy: [master_seed, replication_index]; child stream IDs
  0 (arrivals) and 1 (service). Record actual derived 128-bit seeds in the results.
- Generator: PCG64. Run each replication in a fresh SimPy environment.
- Stable M/M/1: lambda = 12/hour; exponential service mean = 180 seconds;
  mu = 20/hour; rho = 0.6; FIFO; unlimited waiting capacity; no outages.
- Analytical Wq = 270 seconds = 4.5 minutes; Lq = 0.9; utilization = 0.6;
  stationary throughput = 12/hour.
- Warm-up: 2,000 mean-service durations (360,000 seconds). Measurement window:
  20,000 mean-service durations (3,600,000 seconds). Drain cap: 2,000 mean-service
  durations. No cohort waiting targets may remain censored in the benchmark.
- Warm-up sensitivity: all 32 seeds repeated with 4,000 mean-service durations of
  warm-up and the same measurement-window length. Use paired replication differences.
- For Wq, Lq, utilization, and throughput: absolute mean error <= max(4 replication
  standard errors, 3% of analytical expectation). Also require 4 standard errors
  <= 10% of expectation so an imprecise estimate cannot pass by having a wide band.
- Report descriptive 95% Student-t intervals for 32 replication means using
  t(31, 0.975) = 2.039513446. Acceptance uses the more conservative 4-SE envelope;
  these are approximate replication-level methods, not exact probability guarantees.
- Warm-up sensitivity: absolute paired mean difference <= max(4 paired standard
  errors, 3% of expectation), with the same 10% precision ceiling.
- Little's law: use observed cohort arrival rate in customers/second, mean completed
  cohort wait in seconds, and time-average Lq over the identical operating window.
  Report the finite-window residual and boundary correction separately. Require the
  mean uncorrected residual <= max(4 SE, 3% of analytical Lq), with 10% precision
  ceiling. The corrected pathwise identity must agree within 1e-8 customers.
- Independent distribution validation: 32 replicated count samples per rate profile,
  using a separate master seed 20261215; aggregate Poisson counts checked against
  expected count with 6 theoretical standard deviations plus a 1-count discretization
  allowance. Zero-rate segments must contain no arrivals. Moment and CDF checks for
  service distributions use fixed seeds, 100,000 samples each, and six-standard-error
  tolerances calculated from theoretical moments/Bernoulli CDF variance. These are
  conservative diagnostic checks, not evidence that arbitrary distributional errors
  are impossible. Deterministic samples must match exactly.
- Measure a normal-weekday demo, the first base analytical replication, and the full
  replicated suite. Estimate remaining runtime from the preliminary replication;
  report actual timings rather than promising a specific runtime.

References: [M/M/1 formulas](https://www.civil.iitb.ac.in/tvm/nptel/585_Queuing.html),
[NumPy stream construction](https://numpy.org/doc/stable/reference/random/parallel.html).

## Measured results — 2026-12-14

The full first statistical test execution passed without rerolling seeds, reducing
replications, or widening tolerances. All 183 tests passed in 56.49 seconds, including
the existing 142 Phase 1A cases. Statistical checks consumed 55.166456 seconds.
All measurement-cohort waits were known after the bounded drain in all 64 runs.

Machine-readable evidence: [SIMULATION_RESULTS.json](SIMULATION_RESULTS.json) contains
all 32 replication indices, actual arrival/service child seeds, base and doubled-warm-up
metrics, configuration fingerprints, environment, uncertainty, tolerances, and
distribution checks. This is a summary report, not a customer dataset. Master seed
20261214 and replication indices 0..31 were retained exactly; sensitivity runs reuse
the same paired streams. For example, replication 0 uses arrivals seed
245668019369771783830346816083687422232 and service seed
338274696127274588495752735373783106093. The complete published seeds are in the JSON.

Environment: CPython 3.12.10, Windows x86-64, NumPy 2.5.5, SimPy 4.1.2. No Linux or
cross-platform result is claimed. Run metadata records the parent code revision and
dirty status; source changes are not committed under this task's authorization.

### Analytical expectations versus measured replication means

| Metric | Analytical | Simulated mean | Absolute error | Relative error | Replication SE | Descriptive 95% CI |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Wq, minutes | 4.500000 | 4.558643 | 0.058643 | 1.3032% | 0.055910 | [4.444613, 4.672672] |
| Lq, customers | 0.900000 | 0.913036 | 0.013036 | 1.4485% | 0.012021 | [0.888519, 0.937553] |
| Operational utilization | 0.600000 | 0.602065 | 0.002065 | 0.3442% | 0.001675 | [0.598649, 0.605482] |
| Throughput, completions/hour | 12.000000 | 12.015062 | 0.015062 | 0.1255% | 0.023056 | [11.968040, 12.062085] |

All accuracy and precision gates passed. These are means of independent replication
summaries, not standard errors formed by treating correlated customers as independent.
The 95% intervals describe uncertainty; passing is based on the predeclared 4-SE/3%
acceptance and 10% precision rules, not on requiring each 95% interval to cover truth.

### Little's law and boundary effects

For each replication, T is closing minus warm-up in seconds; lambda_hat = measurement
cohort arrivals / T, and Wq_hat is that cohort's mean known wait in seconds. Compute
the product within each replication before averaging (not product of pooled means).
The exact queue-area decomposition when cohort waits are all observed is:

```text
Lq_window = lambda_hat * Wq_cohort
            + (pre-warm-up customers' waiting exposure inside the window
               - measurement-cohort waiting exposure after closing) / T
```

Measured mean Lq = 0.913036276 customers; mean lambda_hat * Wq = 0.913166033 customers.
Their uncorrected mean difference was -0.000129758 customers, with SE 0.000124516 and
95% interval [-0.000383710, 0.000124195]. Mean boundary correction was -0.000129758.
The maximum absolute corrected residual across all 64 runs was 2.220446049e-16
customers, below the predeclared 1e-8 numerical threshold. Finite-window uncorrected
equality was not assumed. The corrected identity also receives a deterministic
hand-calculated carry-out test independent of this stationary benchmark.

### Warm-up sensitivity

Paired differences below are doubled warm-up minus base, with the same window length.

| Metric | Mean difference | Paired SE | 95% interval | Result |
| --- | ---: | ---: | --- | --- |
| Wq, minutes | 0.017732 | 0.022767 | [-0.028702, 0.064165] | Passed |
| Lq, customers | 0.003216 | 0.004930 | [-0.006839, 0.013271] | Passed |
| Utilization | 0.000300 | 0.000531 | [-0.000783, 0.001382] | Passed |
| Throughput/hour | -0.005094 | 0.006632 | [-0.018620, 0.008432] | Passed |

This supports adequacy of the selected warm-up for this moderate-load benchmark;
it does not establish a universal warm-up for near-critical or nonstationary scenarios.

### Arrival and service distribution checks

Across 32 independent count runs, expected/observed totals in the three segments
were 80/74, 0/0, and 640/653. Sample count variances were 1.963710, 0, and 20.442540,
versus Poisson expectations 2.5, 0, and 20. Count and variance diagnostics passed
their theoretical six-SE envelopes. The variance diagnostic uses
Var(sample variance) = lambda/n + 2*lambda^2/(n-1) for independent Poisson counts.

Each service distribution used 100,000 fixed-seed draws:

| Distribution | Expected mean seconds | Measured mean seconds | Additional checks |
| --- | ---: | ---: | --- |
| Deterministic | 180 | 180 | Every draw exactly 180 |
| Exponential | 180 | 179.506096 | Second moment 64576.404796 vs 64800; CDF at median 0.50173 |
| Lognormal, CV 0.5 | 180 | 179.924986 | Second moment 40411.335142 vs 40500; CDF at median 0.50060 |

All moment/CDF criteria passed. Exact per-check limits are preserved in the JSON.
These finite diagnostics complement deterministic rate-boundary and parameterization
tests; conservative statistical checks alone do not prove distributional correctness.

### Performance and memory

Evidence: [SIMULATION_PERFORMANCE.json](SIMULATION_PERFORMANCE.json).

- Representative normal-weekday summary run: 0.131451 seconds; 115 arrivals.
- Preliminary base M/M/1 replication: 0.629388 seconds; 13,129 total arrivals,
  11,913 measurement-cohort arrivals; measured Wq 4.292212 minutes.
- Preliminary estimate for 64 runs: 40.280832 seconds, before full execution.
- Actual base + sensitivity runs: 54.61 seconds at the final progress checkpoint;
  full statistical checks including distributions: 55.166456 seconds.
- Traced Python allocation peaks in separate instrumented runs: 186,379 bytes for
  the representative demo and 9,566,340 bytes for the analytical replication.

Tracemalloc measures Python allocations, not total resident memory or all native
NumPy allocations. Timings vary with machine load and instrumentation. Full retention
mode uses more memory; summary mode retains O(arrivals) raw state and temporarily
validates observations, but does not retain large event traces or all replications'
customer records. No resource constraint prevented completion.

### Actual demonstration output

Command: `& .\.venv\Scripts\python.exe -m queueless.simulation`.
The first recorded invocation printed:

```text
Scenario: normal_weekday (synthetic assumptions)
Configuration fingerprint: 4565e15ba8cf468d16f25f04d24f4495d4dab05ba37fdfd4aad92f5724a8f29d
Master seed: 20261214; replication: 0
Total arrivals: 115 customers
Completed customers: 114 customers
Unfinished customers: 1 customers
Mean waiting time: 0.805605 minutes
Median waiting time: 0.000000 minutes
P90 waiting time: 3.055394 minutes
P95 waiting time: 3.952219 minutes
Maximum queue length: 5 customers
Time-weighted average queue length: 0.386019 customers
Operational counter utilization: 0.533748 fraction
Configured counter utilization: 0.533748 fraction
Throughput: 28.500000 completions/hour
Known waits: 115; censored waits: 0
Measurement window: 0 to 14400 seconds
Execution time: 0.130943 seconds
```

One unfinished customer was in service, so its completed waiting duration was known.
Zero median wait is genuine immediate service, not a missing-value replacement.

## Limitations

- The benchmark validates one stable M/M/1 setting, not all load regimes or M/M/c
  analytic cases. Three-counter behavior has deterministic/integration tests; more
  analytical scenarios would strengthen future validation.
- Near-critical systems, group arrivals, balking, abandonment, interrupted service,
  finite queue capacity, and endogenous demand are not modeled.
- Outage requests are non-preemptive withdrawals, not hard interruptions; schedules
  after closing are currently outside the domain contract.
- Censored finite-day waits are not included in known-wait means; their counts remain
  visible. Those conditional summaries are not unbiased estimates of all final waits.
- Microsecond observation timestamps project raw floating event times; metrics use
  raw timing. Independent seeds and a lock do not prove cross-platform equivalence.
- Same-seed test injections are explicitly marked but not configuration-fingerprinted.
- No real cafeteria validation, ML accuracy, deployment readiness, or user recommendation
  effectiveness is established by these synthetic results.

## Phase 1C regression verification (2026-12-14)

The unchanged scientific tests were rerun with the dataset additions: all 223 tests
passed in 76.95 seconds, including the original 183 tests. The historical benchmark
results and acceptance criteria above, SIMULATION_RESULTS.json and
SIMULATION_PERFORMANCE.json are preserved. This rerun does not replace those measured
values. Observation-only retention was tested for identical observations/metrics.
Pilot structural results are reported separately in PILOT_DATASET_REPORT.md; they
are not evidence of real-world accuracy or a new analytical benchmark.
