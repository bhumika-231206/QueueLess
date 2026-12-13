"""SimPy scheduling with explicit same-time reduction and event-level invariants."""

import hashlib
import math
import platform
import subprocess
from collections.abc import Callable, Generator, Iterable
from datetime import UTC, datetime
from functools import lru_cache
from importlib.metadata import version
from pathlib import Path

import simpy

from queueless.data import validate_dataset
from queueless.domain import (
    ClosingPolicy,
    DatasetProvenance,
    ServiceCounterConfig,
    SimulationRunMetadata,
    SimulationScenario,
    SoftwareVersion,
    SourceType,
)
from queueless.domain.validation import require, utc
from queueless.simulation.arrivals import poisson_arrivals
from queueless.simulation.counters import CounterState
from queueless.simulation.metrics import StateIntegrator, summarize
from queueless.simulation.queue import WaitingQueue
from queueless.simulation.random_streams import generator, stream_manifest
from queueless.simulation.recording import (
    CustomerRecord,
    SimulationEvent,
    observation,
    timestamp,
)
from queueless.simulation.results import SimulationResult
from queueless.simulation.service import sample_service


@lru_cache(maxsize=1)
def _code_identity() -> tuple[str, bool]:
    root = Path(__file__).resolve().parents[3]
    try:
        revision = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True, stderr=subprocess.DEVNULL
        ).strip()
        dirty = bool(
            subprocess.check_output(
                ["git", "status", "--porcelain"],
                cwd=root,
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
        )
        return revision, dirty
    except (OSError, subprocess.CalledProcessError):
        return "unavailable", True


def simulate(
    scenario: SimulationScenario,
    *,
    master_seed: int = 20261214,
    replication_index: int = 0,
    origin: datetime = datetime(2026, 1, 1, tzinfo=UTC),
    summary_only: bool = False,
    retain_events: bool = True,
    arrival_schedule: Iterable[float] | None = None,
    service_sampler: Callable[[ServiceCounterConfig, int], float] | None = None,
) -> SimulationResult:
    """Execute one scenario; injected schedules/samplers are deterministic test seams.

    summary_only omits returned observations/traces, but observations are still built
    and validated once before release. Raw per-customer state supports exact quantiles.
    """
    require(isinstance(scenario, SimulationScenario), "expected SimulationScenario")
    utc(origin, "origin")
    for boundary in (
        scenario.duration_seconds,
        scenario.warmup_seconds,
        scenario.max_drain_seconds,
    ):
        require(
            math.isfinite(boundary * 1e6) and boundary * 1e6 == round(boundary * 1e6),
            "run boundaries must be representable in microseconds",
        )
    streams = stream_manifest(master_seed, replication_index)
    arrival_rng, service_rng = (generator(s.seed) for s in streams)
    fingerprint = scenario.configuration_fingerprint()
    identity = f"{fingerprint}:{master_seed}:{replication_index}:{origin.isoformat()}"
    run_id = hashlib.sha256(identity.encode()).hexdigest()[:24]
    env = simpy.Environment()
    queue = WaitingQueue()
    counters = [
        CounterState(c, c.initially_operational) for c in scenario.location.counters
    ]
    records: list[CustomerRecord] = []
    events: list[SimulationEvent] = []
    pending: list[tuple[str, int | None, int | None, bool | None]] = []
    integrator = StateIntegrator(scenario.warmup_seconds, scenario.duration_seconds)
    completed = 0

    def counts() -> tuple[int, int]:
        return sum(c.customer is not None for c in counters), sum(
            c.operational for c in counters
        )

    def check_and_record(
        kind: str, customer: int | None = None, counter: int | None = None
    ) -> None:
        busy, active = counts()
        require(
            0 <= len(queue) and 0 <= busy <= active <= len(counters),
            "queue/counter invariant violated",
        )
        require(
            len(records) == completed + len(queue) + busy,
            "customer conservation violated",
        )
        require(
            all(c.operational for c in counters if c.customer is not None),
            "busy counter is unavailable",
        )
        if not summary_only and retain_events:
            events.append(
                SimulationEvent(
                    float(env.now),
                    kind,
                    customer,
                    None if counter is None else counters[counter].config.counter_id,
                    len(queue),
                    busy,
                    active,
                )
            )

    def notify_after(
        delay: float, event: tuple[str, int | None, int | None, bool | None]
    ) -> Generator:
        yield env.timeout(delay)
        pending.append(event)

    def arrivals() -> Generator:
        schedule = (
            poisson_arrivals(scenario.arrival_segments, arrival_rng)
            if arrival_schedule is None
            else iter(arrival_schedule)
        )
        previous = 0.0
        for instant in schedule:
            require(
                type(instant) in (float, int)
                and math.isfinite(instant)
                and instant >= previous,
                "invalid arrival schedule",
            )
            if instant >= scenario.duration_seconds:
                break
            yield env.timeout(instant - float(env.now))
            pending.append(("arrival", None, None, None))
            previous = instant

    def dispatch() -> None:
        for i, counter in enumerate(counters):
            if not queue:
                break
            if not counter.operational or counter.customer is not None:
                continue
            customer = queue.next_customer()
            record = records[customer]
            record.begin(float(env.now))
            counter.assign(customer)
            duration = (
                sample_service(counter.config.service_time, service_rng)
                if service_sampler is None
                else service_sampler(counter.config, customer)
            )
            require(
                type(duration) in (float, int)
                and math.isfinite(duration)
                and duration > 0
                and env.now + duration > env.now,
                "invalid service duration/time advance",
            )
            env.process(notify_after(duration, ("complete", customer, i, None)))
            check_and_record("service_start", customer, i)

    env.process(arrivals())
    for change in scenario.availability_events:
        i = next(
            i
            for i, c in enumerate(counters)
            if c.config.counter_id == change.counter_id
        )
        env.process(
            notify_after(
                change.at_seconds, ("availability", None, i, change.operational)
            )
        )
    closing = scenario.duration_seconds
    cap = closing + scenario.max_drain_seconds
    env.process(notify_after(closing, ("closing", None, None, None)))
    if cap > closing:
        env.process(notify_after(cap, ("cap", None, None, None)))
    while True:
        now = float(env.peek())
        require(math.isfinite(now), "scheduler exhausted before declared end")
        busy, active = counts()
        integrator.advance(now, len(queue), busy, active)
        # All producers at this time publish before the deterministic reducer runs.
        while env.peek() == now:
            env.step()
        batch, pending = pending, []
        for kind, customer, counter_index, _ in batch:
            if kind == "complete":
                records[customer].finish(now)
                counters[counter_index].complete(customer)
                completed += 1
                check_and_record("service_end", customer, counter_index)
        for kind, _, counter_index, operational in batch:
            if kind == "availability":
                counters[counter_index].request_availability(operational)
                check_and_record("availability", counter=counter_index)
        dispatch()
        for kind, _, _, _ in batch:
            if kind == "arrival" and now < closing:
                busy, active = counts()
                customer = len(records)
                records.append(CustomerRecord(now, len(queue), active, busy))
                queue.admit(customer)
                check_and_record("arrival", customer)
                dispatch()
                integrator.note_queue(now, len(queue))
        integrator.note_queue(now, len(queue))
        check_and_record("state")
        if now >= closing:
            if (
                scenario.closing_policy is ClosingPolicy.CENSOR
                or now >= cap
                or completed == len(records)
            ):
                end = now
                break
    output = tuple(
        observation(r, i, scenario=scenario, origin=origin, run_id=run_id, end=end)
        for i, r in enumerate(records)
    )
    revision, dirty = _code_identity()
    executed_at = datetime.now(UTC)
    run = SimulationRunMetadata(
        run_id=run_id,
        scenario_id=scenario.scenario_id,
        location_id=scenario.location.location_id,
        replication_index=replication_index,
        simulated_start_time=origin,
        simulated_end_time=timestamp(origin, end),
        executed_at=executed_at,
        master_seed=master_seed,
        streams=streams,
        configuration_fingerprint=fingerprint,
        code_revision=revision,
        code_dirty=dirty,
        python_version=platform.python_version(),
        software_versions=tuple(
            SoftwareVersion(name=name, version=version(name))
            for name in ("queueless", "numpy", "simpy")
        ),
        seed_strategy="numpy-seedsequence-v1-pcg64",
    )
    provenance = DatasetProvenance(
        dataset_id=f"simulation:{run_id}",
        source_type=SourceType.SYNTHETIC,
        created_at=datetime.now(UTC),
        method="QueueSim in-memory simulation"
        + (
            "; injected test schedule/sampler"
            if arrival_schedule is not None or service_sampler is not None
            else ""
        ),
        privacy_note="Anonymous synthetic event IDs; no personal identifiers",
        run_ids=(run_id,),
    )
    validate_dataset(
        output,
        provenance=provenance,
        locations=(scenario.location,),
        scenarios=(scenario,),
        runs=(run,),
    )
    metrics = summarize(records, integrator, len(counters), end)
    return SimulationResult(
        () if summary_only else output,
        tuple(events),
        metrics,
        run,
        provenance,
        summary_only,
    )
