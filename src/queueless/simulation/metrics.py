"""Exact state integrals and explicit arrival-cohort summaries."""

from dataclasses import dataclass

import numpy as np

from queueless.domain.validation import require
from queueless.simulation.recording import CustomerRecord


@dataclass(frozen=True)
class SimulationMetrics:
    total_arrivals: int
    completed_customers: int
    unfinished_customers: int
    cohort_arrivals: int
    cohort_completed: int
    cohort_unfinished: int
    known_wait_count: int
    censored_wait_count: int
    mean_wait_minutes: float | None
    median_wait_minutes: float | None
    p90_wait_minutes: float | None
    p95_wait_minutes: float | None
    maximum_queue_length: int
    average_queue_length: float
    operational_utilization: float | None
    configured_utilization: float
    throughput_per_hour: float
    measurement_seconds: float
    observed_arrival_rate_per_second: float
    little_boundary_correction: float | None
    little_corrected_residual: float | None


class StateIntegrator:
    def __init__(self, warmup: float, closing: float) -> None:
        self.warmup, self.closing = warmup, closing
        self.last_time = 0.0
        self.queue_area = self.busy_area = self.operational_area = 0.0
        self.maximum_queue = 0

    def advance(self, now: float, queue: int, busy: int, operational: int) -> None:
        require(now >= self.last_time, "simulation time moved backwards")
        require(0 <= queue and 0 <= busy <= operational, "invalid queue/counter state")
        elapsed = max(0.0, min(now, self.closing) - max(self.last_time, self.warmup))
        self.queue_area += queue * elapsed
        self.busy_area += busy * elapsed
        self.operational_area += operational * elapsed
        if elapsed > 0:
            self.maximum_queue = max(self.maximum_queue, queue)
        self.last_time = now

    def note_queue(self, now: float, queue: int) -> None:
        if self.warmup <= now < self.closing:
            self.maximum_queue = max(self.maximum_queue, queue)


def summarize(
    records: list[CustomerRecord],
    integrator: StateIntegrator,
    configured: int,
    end: float,
) -> SimulationMetrics:
    a, b = integrator.warmup, integrator.closing
    duration = b - a
    cohort = [r for r in records if a <= r.arrival < b]
    waits = [(r.start - r.arrival) / 60 for r in cohort if r.start is not None]
    quantiles = (
        [float(v) for v in np.quantile(waits, [0.5, 0.9, 0.95], method="linear")]
        if waits
        else [None] * 3
    )
    completed = sum(r.end is not None for r in records)
    cohort_completed = sum(r.end is not None for r in cohort)
    correction = residual = None
    if len(waits) == len(cohort):
        carry_in = sum(
            max(0, min(r.start if r.start is not None else end, b) - a)
            for r in records
            if r.arrival < a
        )
        carry_out = sum(max(0, r.start - b) for r in cohort)
        correction = (carry_in - carry_out) / duration
        residual = (
            integrator.queue_area / duration - sum(waits) * 60 / duration - correction
        )
    return SimulationMetrics(
        len(records),
        completed,
        len(records) - completed,
        len(cohort),
        cohort_completed,
        len(cohort) - cohort_completed,
        len(waits),
        len(cohort) - len(waits),
        float(np.mean(waits)) if waits else None,
        *quantiles,
        integrator.maximum_queue,
        integrator.queue_area / duration,
        integrator.busy_area / integrator.operational_area
        if integrator.operational_area
        else None,
        integrator.busy_area / (configured * duration),
        sum(r.end is not None and a <= r.end < b for r in records) * 3600 / duration,
        duration,
        len(cohort) / duration,
        correction,
        residual,
    )
