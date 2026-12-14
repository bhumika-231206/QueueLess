# Prediction-time feature availability

Phase 2 performs retrospective analysis only. No fitted transform or ML model exists.
The existing four-field ArrivalFeatures contract is unchanged and tested explicitly.
Eligibility always requires that a measurement was actually available at the origin;
timestamps alone cannot establish reporting latency in future real observations.

| Candidate and definition | Units | Source | Earliest availability | Missingness | Leakage risk | Real-world feasibility | Arrival eligibility | 15/30/60-minute eligibility |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Arrival time | UTC timestamp | Observation | Arrival | Required | Low at current arrival; future arrival time is a task definition, not a realized observation | Clock with documented precision | Yes | Target time known from forecast horizon; no future observation lookup |
| Queue length just before arrival | Customers waiting | Observation | Measurement at arrival | Preserve None | High if measured later | Anonymous manual/sensor count | Yes, when timely | Only earlier measured state/history, never future realized queue |
| Operational counters | Counters | Observation | Measurement at arrival | Preserve None | Future actual outage/recovery leaks | Staff or sensor state | Yes | Current state and genuinely published plans; actual future state unavailable |
| Busy counters | Counters serving | Observation | Measurement at arrival | Preserve None | Future assignments leak | Anonymous operational count | Yes | Current/past only; forecast future busy count separately |
| Idle counters, operational minus busy | Counters | Above two measurements | Both available | Undefined if either missing | Same as inputs | Derivable | Conceptually eligible; not added to current allowlist | Only from origin-available state |
| Historical arrival rate over a past window | Arrivals/minute | Past event timestamps | Window closed and observations received | Missing for inadequate history | Centered or future windows leak | Requires reliable anonymous counts | Future candidate, not implemented | Past-only window at forecast origin |
| Historical completed service mean/variability | Minutes / dimensionless CV | Past completed services | Service end received | Missing with insufficient completions | Using unfinished future service leaks; completion selection bias | Requires event timing | Future candidate, not implemented | Same past-only rule |
| Past observed waits/queue history | Minutes / customers | Past events | Wait known at service start, queue at measurement receipt | Preserve absence and coverage | Including later-resolved waits leaks | Anonymous event linkage within session | Future candidate | Past-only availability joins required |
| Published staffing schedule | Counters and planned times | Operational schedule | Publication before origin | Unknown if no schedule | Retrospective revised plans leak | Feasible with business integration | Context if genuinely known | Eligible plans, versioned as known at origin; not future actual availability |
| Realized service start/end and service duration | UTC / minutes | Outcome | After respective event | Missing/censored retained | Direct target leakage | Measurable after event | No for that customer's prediction | No future realized outcomes |
| Outcome status, cutoff, incomplete reason | Category / UTC | Follow-up | At cutoff or event | Explicit unknown | Reveals later follow-up/outcome | Measurable after follow-up | No | No |
| Configured arrival intensity and service distribution | Arrivals/minute, seconds, CV | Simulator configuration | Known to simulator author | Present synthetic only | Gives oracle information absent in deployment | Must estimate from past real observations instead | Research-only | Research-only |
| Offered traffic intensity rho | Dimensionless | Simulator rate/capacity annotations | Retrospective configuration/state join | Infinite for positive demand/zero capacity; undefined 0/0 | Oracle parameters and realized capacity | Only an estimated analogue could be deployed | Research-only implementation | Research-only implementation |
| Run/scenario/location/event identifiers, seeds, fingerprints, split | Identifiers | Provenance | Dataset construction | Required where contracted | Memorization, configuration/split identification | Location can be context but is not currently allowlisted | Grouping/audit only | Grouping/audit only |

The exploratory association matrix deliberately includes outcomes and simulator load.
It is labeled retrospective and is never exported as a prediction feature matrix.
Phase 3 must fit transforms only on training runs; validation is for scoped checks,
and ID/OOD test outcomes remain reserved for final evaluation. Collection permission,
clock accuracy and measurement latency need a real-world protocol before deployment.

## Phase 3B implemented ML feature version arrival_ml_v1

The ML transformer selects only queue, active, busy and UTC minute-of-day inputs.
It derives idle=active-busy, cyclic time encodings, queue/active and busy/active ratios,
fixed missingness indicators and zero-capacity status. Ratios are undefined at zero or
missing capacity. No follow-up or outcome field enters the transformer. Extra raw frame
columns are excluded; invalid counts and busy>active states fail explicitly.

Imputation and (for linear/logistic models) scaling fit separately in each training
fold. All-missing training columns are retained as zero imputed values with explicit
missingness flags. Unknown busy measurements never become observed idle counters.
History is excluded until actual receipt timestamps support causal availability.
Configuration/run labels are grouping metadata only. See ML_PROTOCOL.md for the
frozen derivative groups, ablations, and physically valid joint permutations.
