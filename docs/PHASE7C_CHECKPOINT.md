# Phase 7C-A constrained Docker checkpoint

Initial state: HEAD `d0d45fe77e497b964f1c8de91513b8569c90ff91`; preserved all 22 pre-existing Phase 7B changes. The starting worktree was not clean by instruction. No source or scientific files were modified by this checkpoint.

Built the existing cached cloud image `queueless-cloud:phase7b` (728,537,677 bytes, image ID `sha256:1faab0b354f979bfb7cff13da2af4d8d98f8276dd7244af6da21b06f8cc33ec6`). Started the test container on loopback only, with 512,000,000-byte memory and memory-plus-swap limits, 0.1 CPU, one worker, uid10001, read-only root, existing native thread limits, and the verified serving bundle mounted read-only.

Cgroups confirmed `memory.max=512000000`, `memory.swap.max=0`, `cpu.max=10000 100000`. Readiness and health returned 200; `/dashboard` returned 200. One synthetic prediction returned restricted Y15=6.548007488 minutes. Service probabilities were withheld as `standalone_point_incompatible`, preserving the serving guard.

Initial memory sample: `memory.current=266,477,568` bytes; `memory.peak=270,295,040` bytes after the single smoke prediction; Docker stats showed 144.3 MiB / 488.3 MiB and 0.20% CPU at one instant. Cgroup CPU showed throttling during startup (566 of 576 periods); this brief startup sample is not a sustained capacity result. No load or soak test was performed. The named test container is stopped.

GO for 7C-B sustained constrained testing, with CPU throttling and approximately 270 MB initial peak already observed. This does not establish capacity under load. No commit, push, upload, cloud deployment, paid service, dataset access, or protected outcome access occurred. Machine-readable readings are in [PHASE7C_EVIDENCE.json](PHASE7C_EVIDENCE.json).

## Phase 7C-E — Browser reliability and regression

The prior 30-second Compose research-page timeout remains unexplained. Available records show the page had rendered its research content; a local development-harness retry passed, but that does not establish reliability under the constrained container. Five repeated runs of the affected research workflow passed on the local development harness.

The Docker daemon was unavailable during this phase. Constrained cloud-container and Compose browser checks were therefore unexecuted; no test containers were started. This is not evidence that the timeout is resolved.

Regression results recorded for this phase: artifact-free backend pytest 394 passed, 9 deselected, 5 warnings; trusted full backend pytest 403 passed, 5 warnings; frontend typecheck, lint, format and production build passed; frontend unit tests 42 passed; Ruff lint passed and Ruff format check passed for 207 files; pip check and Git whitespace checks passed. Frontend dependency-tree verification passed. npm audit --offline --audit-level=high reported zero vulnerabilities using local audit metadata.

Scanner coverage was limited to npm audit. A Python dependency vulnerability scanner, container image scanner and external security scan were not run because they were unavailable/not installed. Protected outcomes were not accessed.

Outcome: **NO-GO for Phase 7C-F** until constrained cloud browser tests can run and the previous Compose timeout is investigated in its target environment.

## Phase 7C-F — Model cloud-use authorization review

Read-only review of tracked licensing documentation, model protocols and serving receipts, Linux dependency lock, frontend lock, cloud Dockerfile, bootstrap and bundle verifier completed. The three serving models originate from QueueLess training protocols using synthetic research data; the records do not identify external pretrained weights. This does not independently prove ownership or authorize cloud use or redistribution.

Source MIT permission is separate from model artifacts, datasets, dependencies and built images. No private Render transfer or public model redistribution approval is recorded. The direct dependency inventory exists, but complete transitive/native notices and an image SBOM remain outstanding; Docker was unavailable for image inspection. The checked-in provisioning code requires a trusted mounted secret file and validates the archive and member hashes before model loading. See [CLOUD_MODEL_AUTHORIZATION_REVIEW.md](CLOUD_MODEL_AUTHORIZATION_REVIEW.md) for owner decisions and the procedure.

**Decision: NO-GO for cloud model provisioning or deployment** pending explicit owner authorization for private transfer, review of provider secret handling, and complete image/dependency notice review. No external transfer or protected outcome access occurred.

## Phase 7C-G — Final acceptance and evidence consolidation

Consolidated the available 7C-A, 7C-E and 7C-F records without repeating expensive tests. Eight serving-file hashes and the Phase 3D protocol hash matched. Tracked Phase 3A–3D evidence and the revision map remain unchanged. Frozen dataset files/manifests are absent, so only their recorded identities could be confirmed; current dataset bytes were not rehashed.

Startup/restart, sustained-load, latency/throughput/concurrency, overload, constrained 7C-D security and constrained browser measurements are not recorded. The 7C-A resource configuration was verified, with one smoke peak sample of 270,295,040 bytes and CPU throttling at startup. This does not establish requested resource acceptance. Five local-dev research workflow repeats passed, but the old Compose timeout remains unexplained and constrained browser validation was unexecuted when Docker was unavailable.

Regression totals and scanner scope are recorded in PHASE7C_REPORT.md and PHASE7C_EVIDENCE.json. Model transfer/redistribution rights remain unresolved; see CLOUD_MODEL_AUTHORIZATION_REVIEW.md.

**Final 7C outcome: NO-GO for Phase 7D.** Do not proceed to cloud provisioning or deployment until owner authorization, notices review, constrained resource/security/browser tests, and dataset integrity verification are complete.


## Phase 7C-B - Startup and restart validation

Actual outcomes are in PHASE7C_EVIDENCE.json under phase7c_b. Cold starts 5/5; ordinary restarts 5/5. Execution error: none. Peak bytes: 398471168; under 400 MiB: True. Failure cases all failed closed: True. Test containers stopped. No regression suite repeated.


## Phase 7C-C1 - Short inference benchmark

Reusable script: tools/benchmark_cloud.py. Cached image and trusted bundle verified; 512,000,000-byte memory, zero swap, 0.1 CPU and one worker retained. Single hypothetical empty, nonempty and high-load predictions returned 200; all three had probabilities withheld by the existing consistency guard. Batches 4/8/16 returned 200; batch 17 returned 413. Concurrency 1/2/4/8/16 produced controlled 503 overloads. Across 38 requests: {'200': 16, '413': 1, '503': 21}. Successful latency median 2276.3 ms, P95 4293.7 ms; rejected latency median 1386.7 ms. Peak memory 157696000 bytes (<400 MiB), OOM events zero and automatic restarts zero. CPU throttling after readiness: 234/579 periods. All test containers stopped. The first script attempt failed on an obsolete response field and is preserved in an ignored local receipt plus this evidence. No sustained test was run. GO for 7C-C2 only.


## Phase 7C-C2 - Sustained load validation

Local mixed traffic ran 1344.5 seconds (target 900), with 125 regular requests, 3 16-request bursts, 1 slow-client probe and 1 cancellation attempt. Inference responses: {'200': 50, '503': 42, '429': 6}. Successful inference latency median 2798.4 ms, P95 471203.1 ms; rejected median 1190.2 ms. Peak cgroup memory 404467712 bytes (<400 MiB by 14962688 bytes); post-load 30-second current memory 403808256 bytes. CPU throttling 905/1124 periods; OOM zero and automatic restarts zero. The slow client received 408 and the cancellation was sent and closed. Health was {'200': 25}; readiness was {'200': 25}, but one readiness, single and batch response each took about 471 seconds, and burst inference reached about 754 seconds. The tool connection reset during this run; the cause of the stall is unresolved. Bounded 429/503 responses were observed, but no unbounded-queue conclusion is supported. Container stopped. NO-GO for 7C-D until responsiveness is explained and reverified.


## Phase 7C-C3 - Sustained-load diagnosis

C2 completed 25 ticks x five regular requests (125), three bursts x 16 (48), one slow-client probe and one cancellation attempt. The client awaited each tick before scheduling the next; 1344.5 seconds of elapsed time did not establish uninterrupted 15-minute traffic. Its 90-second urllib timeout was a socket inactivity timeout, not a whole-request deadline. One tick at elapsed 115 seconds had readiness, single and batch latencies around 471 seconds; burst requests reached about 754 seconds. The container recorded only 1124 cgroup CPU periods (about 112.4 seconds) over 1344.5 wall seconds. Host/Docker pause and tool interruption are plausible but unproven. The app has active-request and inference-permit caps; no evidence justifies changing serving controls.

Short diagnostic runs kept 512,000,000-byte memory, zero swap, one worker and existing security controls. At 0.1/0.25/0.5 vCPU, startup readiness was 53.75/17.16/9.25 seconds; peak memory 402,845,696/150,831,104/151,502,848 bytes; idle health max 60.8/56.5/32.9 ms; idle readiness max 98.0/22.1/16.2 ms; single inference max 2600/963/435 ms. Each eight-request burst produced controlled 503 responses. No OOM or unexpected restart occurred; all test containers stopped. Higher CPU values are diagnostic only and do not imply Render Free allocation.

Recommendation: correct only the benchmark scheduling/deadline/heartbeat instrumentation, then repeat sustained acceptance with the original 0.1 CPU. NO-GO for 7C-D while C2 responsiveness and continuous-traffic acceptance remain unverified.

## Phase 7C-C4A - Benchmark harness repair

Repaired the local sustained benchmark harness with fixed monotonic cadence, bounded outstanding requests, explicit skipped-tick accounting, a 20-second whole-request deadline with child cleanup, independent client and container heartbeats, invalid-interval flags, and atomic incremental receipts. Five focused unittest checks passed. Original C2 evidence and the first smoke receipt were preserved.

The corrected two-minute smoke ran 124.75 seconds: 138 scheduled = 114 completed + 24 skipped. Peak memory was 153,997,312 bytes; OOM and automatic restart counts were zero. No client pause, Docker pause or cgroup-wall gap was flagged. A separate 30-second probe confirmed HTTP 408 for a slow client and a sent-and-closed cancellation. All test containers stopped.

GO for a new full sustained benchmark only. The prior C2 responsiveness failure remains unresolved.

## Phase 7C-C4B first acceptance attempt

The corrected harness ran continuously but its traffic window was 898.079 seconds, below the required 900 seconds. It scheduled 1030 requests: 942 completed and 88 explicitly skipped. No pause was detected, OOM/restarts were zero, and peak memory was 407,719,936 bytes. This attempt is invalid for the duration criterion. Its ignored raw receipt was preserved as phase7c_c4b_attempt1.json. The scheduler excluded the tick at 900 seconds; the boundary was corrected before a new full run.


## Phase 7C-C4B - Corrected sustained benchmark

The first run lasted 898.079 seconds and remains preserved as an invalid duration attempt. The corrected rerun scheduled traffic through the 900-second boundary: 900.031 seconds of scheduling and 901.390 seconds including bounded drain. Its 1043 scheduled requests reconcile to 950 completed, 93 explicitly skipped and zero outstanding. Five slow-client requests received 408; five cancellation requests were sent and closed. All 179 frontend and health requests returned 200. Readiness returned 200 for 178 of 179; one readiness and one single inference request at tick 136 timed out after about 18.031 seconds. The slowest health response took 16.187 seconds. No client or Docker pause was detected; the maximum client heartbeat gap was 1.031 seconds.

Successful inference latency median 1578.0 ms, P95 3346.4 ms; rejected inference median 875.0 ms. Peak memory 407916544 bytes (<400 MiB), post-load current 407207936 bytes, CPU throttled 5035/6820 periods. OOM events and unexpected restarts were zero. Bounded client skips and controlled 429/503 overload responses were recorded. The container was stopped and removed. NO-GO for 7C-D because health/readiness responsiveness was not consistently maintained under load. See PHASE7C_EVIDENCE.json for all counts and limits.

## Phase 7C-C5 - Targeted application performance diagnosis

The valid 901.39-second C4B run remains a responsiveness failure (health max 16.187 s; one readiness timeout near 18.031 s). It was not repeated. Source inspection found synchronous FastAPI health/readiness handlers sharing worker dispatch with inference. Every readiness call opens a SQLite write transaction for schema and table checks. CloudBoundary caps active requests at eight, including health/readiness; health/readiness bypass rate limits only. Inference permits are nonblocking (two concurrent), and the one-worker image sets native numerical thread limits to one.

A temporary, read-only-mounted runtime instrument ran two short nine-tick mixed profiles at the unchanged 0.1 CPU, 512,000,000-byte memory and zero-swap limits. The 122 mixed requests had 18/18 health and 18/18 readiness successes, no timeouts, 19 rate-limit 429s and 20 controlled 503s. Idle health/ready maxima were 94/78 ms; mixed health P95/max were 1,766/2,562 ms, readiness P95/max 3,156/3,203 ms. Event-loop lag (100-ms ticker, 900 samples) had P95 1,101.9 ms, maximum 1,899.1 ms. Inference worker-entry maximum was 1,802.5 ms; permit acquisition maximum was 0.013 ms; successful model execution maximum was 4,501.2 ms. SQLite readiness probe maximum was 2,742.3 ms under contention. All times are wall-clock; instrumentation adds overhead and short profiles do not establish sustained reliability.

Cgroup peak was 404,021,248 bytes (385.3 MiB, below 400 MiB) versus 398,143,488 bytes before mixed load; current after load was 403,693,568 bytes. CPU was throttled in 476 of 819 additional periods. OOM and restart counts were zero. The transient memory rise is about 5.9 MB; its allocation source was not isolated. The diagnostic container was stopped.

Diagnosis: 0.1-CPU contention creates substantial event-loop delay and worker dispatch delay across endpoints. The SQLite readiness probe adds wall time under contention; the inference permit itself does not queue. The short profile supports this mechanism but cannot attribute the 16–18-second C4B tail to one component. Proposed smallest changes for a later approved step: make liveness an async constant-time handler; reduce readiness probe cost without stale/false-ready reporting; reserve health/readiness admission under load; only consider lowering concurrent inference after focused comparison. Preserve security and scientific outputs.

Prospective responsiveness targets for review: bounded mixed health P95 <=1 s and max <=3 s; readiness P95 <=2 s and max <=5 s; zero health/readiness timeouts. Keep the existing <400 MiB peak, zero-OOM/restart and controlled-overload criteria. Validate each focused change with short profiles and then a new uninterrupted 15-minute run. No application code changed in C5. **NO-GO for 7C-D** until responsiveness passes sustained revalidation.

## Phase 7C-C6A - Targeted cloud performance optimization

The valid C4B 901.39-second responsiveness failure remains preserved. C6A made three sequential application changes and ran focused tests plus the same two-by-nine-tick short mixed profile after each. All profiles used 0.1 CPU, 512,000,000-byte memory, zero swap, one worker, the trusted local serving bundle and unchanged security controls. Temporary runtime instrumentation adds overhead; the short samples do not establish sustained reliability.

| Variant | Health P95/max ms | Ready P95/max ms | Event-loop lag P95 ms | CPU throttled/periods | Peak bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| C5 baseline | 1766 / 2562 | 3156 / 3203 | 1101.9 | 476 / 819 | 404021248 |
| Async health | 203 / 500 | 3406 / 5094 | 1591.8 | 488 / 808 | 393338880 |
| Bounded readiness probe | 656 / 703 | 562 / 765 | 1410.9 | 508 / 858 | 404553728 |
| Two reserved probe slots | 594 / 703 | 703 / 719 | 2006.8 | 503 / 835 | 404226048 |

Each variant completed 122 mixed requests with 18/18 health and 18/18 readiness successes, zero probe timeouts, zero OOMs and zero unexpected restarts. All peaks were below 400 MiB (419430400 bytes). The final profile met the prospective short-profile targets: health P95 <=1 s and max <=3 s; readiness P95 <=2 s and max <=5 s. Event-loop lag and CPU throttling remain material; the reserved slots prevent admission rejection at eight ordinary active requests but did not establish a latency improvement.

Changes: liveness is now an async lightweight handler. Readiness has a one-second background SQLite probe, three-second maximum age and file-identity check; stale or changed database state fails closed, with no indefinite stale-ready response. Two bounded health/readiness slots are separate from the existing eight ordinary request slots. Inference concurrency stays at two; models, prediction outputs and security policy are unchanged.

Focused tests: 41 passed/1 artifact-dependent deselected after liveness; 50 passed/6 deselected after readiness; 50 passed/6 deselected after admission isolation; final focused regression 51 passed/6 deselected with one existing Starlette deprecation warning. Ruff lint and format checks passed. The first borrowed-venv test command failed collection because PYTHONPATH pointed at the original installed package; the corrected clone-source run passed. No test was weakened.

A trusted synthetic smoke on the final local image returned Y15 6.548007488250732 minutes, retained probability withholding reason standalone_point_incompatible and separate interval-model identity. Health and readiness returned 200; operator analytics and ingestion returned 403. The serving bundle hash was verified before use. All diagnostic and smoke containers stopped.

The three diagnostic images derive from the verified phase7b cloud image and copy only changed Python source. A full Dockerfile rebuild was attempted but interrupted while its unrelated frontend npm ci stage waited; this remains a reproducible deployment-build check for C6B. No 15-minute benchmark was repeated.

**GO for C6B sustained revalidation only. NO-GO for 7C-D or cloud deployment** until the uninterrupted sustained run meets responsiveness and resource criteria and the full deployment image build is verified.

## Phase 7C-C6B1 - Full deployment image build and smoke verification

The complete deploy/render.Dockerfile built successfully and was tagged queueless-cloud:phase7c-c6b1. Exact image ID: sha256:8c7271483044753057e2526f1c197d7fc670195672d51ef53a4d699df1f8de29; size 728542432 bytes. The source-input fingerprint is SHA-256 01498093fc14e26d9fd92fb740422a423e7b1c57b960b4c1b2ef2a0239a103d6 over 146 selected files. The optimized API source hash matched inside the image. The Python lock builder layer was reused from Docker cache; runtime pip check found no broken requirements. Frontend npm ci installed 159 locked packages in 104.8 seconds and Vite built successfully in 29.0 seconds. A bounded registry ping succeeded. The earlier perceived npm stall was a slow download, not a lock mismatch; no lock or registry trust settings changed.

A local container used 0.1 CPU, 512000000-byte memory and memory-plus-swap limits, zero effective swap, one worker, uid 10001, read-only root, restricted capabilities and a read-only trusted serving-bundle mount. Dynamic PORT=10082 served health, readiness, frontend and both referenced frontend assets with HTTP 200. Readiness took 90.62 seconds from cached-image start. The known synthetic prediction returned restricted Y15 6.548007488250732 minutes, preserved probability withholding reason standalone_point_incompatible and kept the interval point model separate. Operator analytics and ingestion returned 403. Moving only the throwaway container's demo database made readiness return 503; restoring it returned 200. Missing and locally corrupted bundles each exited with code 1 before serving. The bundle archive and member hashes are verified before deserialization.

Effective cgroups were memory.max=512000000, memory.swap.max=0 and cpu.max=10000 100000. Smoke peak memory was 403660800 bytes (<400 MiB); CPU was throttled in 1109 of 1124 periods. OOM and restart counts were zero. All test containers were stopped/removed; the verified image remains locally tagged. The full receipt is in PHASE7C_C6B1_VERIFICATION.json. No sustained benchmark was run.

**GO for C6B2 only with the exact image ID above. NO-GO for 7C-D or deployment** until uninterrupted sustained responsiveness and resource acceptance pass. The earlier C4B failure remains preserved.

## Phase 7C-C6B2 - Final sustained revalidation against full image

Verified the C6B1 receipt, exact deployment image ID sha256:8c7271483044753057e2526f1c197d7fc670195672d51ef53a4d699df1f8de29, 146-file source fingerprint 01498093fc14e26d9fd92fb740422a423e7b1c57b960b4c1b2ef2a0239a103d6 and trusted bundle hash before testing. The corrected sustained harness gained only image-tag and expected-ID CLI arguments; cadence, workload, deadlines, limits and acceptance criteria were unchanged. Its five focused tests passed. The existing harness has 22 Ruff style findings, which were not changed during this measurement.

The local full deployment image ran at 0.1 CPU, 512000000-byte memory, zero swap and one worker. Fixed-cadence scheduling lasted 900.062 seconds; wall time including bounded drain was 909.359 seconds. No client pause, Docker pause or cgroup-wall gap was flagged. Maximum client heartbeat gap was 1.047 seconds. The longest container-heartbeat gap was 23.593 seconds, but cgroup periods advanced across the run (9027 periods), so the harness did not classify a host/Docker suspension. Counts reconcile exactly: 1043 scheduled = 826 completed + 217 explicitly skipped for client capacity + 0 outstanding.

Health: 171 HTTP 200, 2 HTTP 503 and 3 curl timeouts; P95 4840 ms, max 18109 ms. Readiness: 107 HTTP 200, 57 HTTP 503 and 2 curl timeouts; P95 4715 ms, max 18109 ms. Frontend: 171 HTTP 200, 3 HTTP 503 and 3 curl timeouts. Inference: 216 HTTP 200, 77 HTTP 503 and 4 curl timeouts. Successful inference median/P95/max were 9546.5/13004.3/15172 ms; rejected inference median/P95/max were 4469/7062/7359 ms. Slow-client probes returned four HTTP 408s and one client error; all five cancellation probes were sent and closed. HTTP 503 response bodies were not retained by the benchmark, so their individual API error payloads were not verified in this run.

Peak cgroup memory was 406380544 bytes (<400 MiB), and memory.current after the five-second post-load wait was 405540864 bytes. CPU was throttled in 8762 of 9027 periods; CPU usage delta was 87922373 microseconds. OOM and automatic restart counts were zero. The test container was stopped and removed; the verified image remains locally tagged. The full ignored raw receipt is artifacts/cloud/phase7c_c6b2.json; machine-readable summary is in PHASE7C_EVIDENCE.json.

Compared with the prior valid 901.390-second C4B failure, C6B2 completed 124 fewer requests and skipped 124 more. Health P95 worsened from 1281 to 4840 ms, readiness P95 from 3390 to 4715 ms, and health/readiness timeouts rose from 0/1 to 3/2. Both runs stayed below the memory limit and had no OOM or restart. The present run is valid but failed every health/readiness latency target and the zero-timeout criterion. Readiness also returned 503 on 57 of 166 completed probes.

**NO-GO for 7C-D.** Preserve the C4B and C6B2 failures. Do not claim sustained public-demo responsiveness from the passing short C6A profiles. No application, security, scientific or acceptance changes were made; no 15-minute rerun is authorized by this checkpoint.

## Phase 7C-H - Hosting feasibility reassessment

Reused the exact full deployment image sha256:8c7271483044753057e2526f1c197d7fc670195672d51ef53a4d699df1f8de29. Three separate 180-second fixed-cadence mixed profiles ran at 0.25, 0.5 and 1.0 CPU, with the same workload, 512000000-byte memory and memory-plus-swap limits, zero effective swap, one worker, eight max outstanding requests and existing security controls. The harness added CPU selection and HTTP 503 body capture only; six focused harness tests passed. No 0.1-CPU sustained run was repeated.

| CPU | Health P95/max ms | Ready P95/max ms | Successful inference median/P95 ms | Completed/skipped | CPU throttled/periods | Peak bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.25 | 344 / 625 | 329 / 625 | 1641 / 3032 | 198 / 21 | 962 / 1517 | 405348352 |
| 0.5 | 94 / 125 | 69.2 / 125 | 250 / 459.8 | 199 / 20 | 159 / 1038 | 155852800 |
| 1.0 | 66 / 110 | 63 / 78 | 140 / 246.3 | 199 / 20 | 16 / 989 | 407441408 |

Every profile scheduled 219 requests, reconciled completed plus skipped to 219 with zero outstanding, and had no transport timeout, OOM, automatic restart or measurement-invalidating pause flag. All 37 health and 37 readiness requests returned 200 at each CPU allocation. Peak memory remained below 400 MiB, though the observed peaks varied substantially with cgroup accounting and leave limited headroom in the 0.25 and 1.0 runs. Post-load current memory was 404865024 / 153022464 / 404717568 bytes respectively. The maximum client heartbeat gap was 1.047 / 1.016 / 1.016 seconds. All 28 HTTP 503 bodies were retained in ignored local receipts and parsed as controlled JSON errors with code http_error; only aggregate codes are tracked in PHASE7C_EVIDENCE.json. Inference 503s remain expected under bounded admission. No request was silently dropped.

The lowest tested CPU meeting the existing health/readiness targets in these three-minute local profiles was 0.25. This does not prove a 15-minute sustained pass at 0.25 CPU or hosted behavior. The earlier valid 0.1-CPU C6B2 failure (health P95/max 4840/18109 ms, readiness P95/max 4715/18109 ms, five probe timeouts) remains unchanged.

As checked against current provider documentation, [Render Free](https://render.com/docs/compute-plans) provides 0.1 CPU/512 MB; the 0.5-CPU/512-MB Render plan is [paid at $7/month](https://render.com/pricing). [Koyeb Free](https://www.koyeb.com/docs/reference/instances) also provides 0.1 vCPU/512 MB. [Hugging Face CPU Basic](https://huggingface.co/docs/hub/en/spaces-overview) has no hourly hardware charge, but creating a Docker Space requires a paid plan. [Cloud Run](https://cloud.google.com/run/pricing) has a free usage allowance but requires billing and can charge overages; it is not verified as a strict zero-spend deployment for this project. Provider-hosted CPU scheduling, cold starts, artifact transfer and cost behavior remain untested.

**Decision: NO-GO for a public full-stack Render Free deployment at a strict INR 0 budget.** No reviewed free full-stack plan provides the locally passing 0.25 CPU or higher. Keep the verified full-stack experience local. A free static-only portfolio presentation would be a separate, reduced-functionality proposal requiring approval; it would not provide live inference. All three test containers were stopped and the image retained. No commit, push, upload or deployment occurred.
