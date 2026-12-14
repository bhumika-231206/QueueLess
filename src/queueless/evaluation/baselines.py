"""Training-only empirical baselines and explicitly qualified queue formulas."""

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.special import gammaln


@dataclass(frozen=True)
class Estimate:
    value: float | None
    available: bool
    reason: str | None = None
    kind: str = "point"


class GlobalBaseline:
    def __init__(self, statistic="mean"):
        if statistic not in ("mean", "median"):
            raise ValueError("unsupported statistic")
        self.statistic = statistic
        self.value = None

    def fit(self, frame, target="y15"):
        x = pd.to_numeric(frame[target], errors="coerce").dropna()
        if x.empty:
            raise ValueError("no eligible training targets")
        self.value = float(x.mean() if self.statistic == "mean" else x.median())
        return self

    def predict(self, frame):
        if self.value is None:
            raise RuntimeError("fit on training data first")
        return np.full(len(frame), self.value)


class GroupBaseline:
    def __init__(self, keys, statistic="mean", minimum=30):
        self.keys = tuple(keys)
        self.statistic = statistic
        self.minimum = minimum
        self.table = {}

    def fit(self, frame, target="y15"):
        for key, g in frame.groupby(list(self.keys), dropna=False):
            x = pd.to_numeric(g[target], errors="coerce").dropna()
            if len(x) >= self.minimum:
                self.table[key if isinstance(key, tuple) else (key,)] = float(
                    x.mean() if self.statistic == "mean" else x.median()
                )
        return self

    def predict(self, frame, fallback):
        result = []
        reasons = []
        for _, row in frame.iterrows():
            key = tuple(row[k] for k in self.keys)
            value = self.table.get(key)
            if value is None:
                result.append(fallback)
                reasons.append("cold_start_or_sparse_group")
            else:
                result.append(value)
                reasons.append(None)
        return np.asarray(result), reasons


def mmc(
    arrival_rate, service_rate, counters, horizon=None, assumptions_supported=True
) -> Estimate:
    """Rates per minute; restricted result is analytical E[min(Wq,tau)]."""
    values = (arrival_rate, service_rate, counters)
    if any(x is None or not math.isfinite(float(x)) for x in values):
        return Estimate(None, False, "missing_or_nonfinite_rate")
    lam, mu, c = float(arrival_rate), float(service_rate), int(counters)
    if lam < 0 or mu <= 0 or c < 0 or c != counters:
        return Estimate(None, False, "invalid_parameters")
    if c == 0:
        return Estimate(None, False, "zero_operational_counters")
    if lam == 0:
        return Estimate(
            0.0,
            True,
            None,
            "restricted_expectation" if horizon is not None else "steady_state",
        )
    a = lam / mu
    rho = a / c
    if rho >= 1:
        return Estimate(None, False, "unstable_rho_ge_1")
    if not assumptions_supported:
        return Estimate(None, False, "stationary_assumptions_unsupported")
    # Erlang-C via log terms avoids overflow for large c.
    logs = np.array([k * math.log(a) - gammaln(k + 1) for k in range(c)])
    log_tail = c * math.log(a) - gammaln(c + 1) - math.log1p(-rho)
    scale = max(float(logs.max()), log_tail)
    denom = np.exp(logs - scale).sum() + math.exp(log_tail - scale)
    p = math.exp(log_tail - scale) / denom
    r = c * mu - lam
    if horizon is None:
        return Estimate(p / r, True, None, "steady_state")
    if horizon < 0 or not math.isfinite(horizon):
        return Estimate(None, False, "invalid_horizon")
    x = r * horizon
    restricted = p * (-math.expm1(-x)) / r
    return Estimate(restricted, True, None, "restricted_expectation")


def service_probability(arrival_rate, service_rate, counters, horizon) -> Estimate:
    """M/M/c probability service starts within tau, with rates per minute."""
    if horizon is None or not math.isfinite(float(horizon)) or horizon < 0:
        return Estimate(None, False, "invalid_horizon")
    steady = mmc(arrival_rate, service_rate, counters)
    if not steady.available:
        return steady
    lam, mu, c = float(arrival_rate), float(service_rate), int(counters)
    if lam == 0:
        return Estimate(1.0, True, None, "service_probability")
    a = lam / mu
    rho = a / c
    logs = np.array([k * math.log(a) - gammaln(k + 1) for k in range(c)])
    log_tail = c * math.log(a) - gammaln(c + 1) - math.log1p(-rho)
    scale = max(float(logs.max()), log_tail)
    denom = np.exp(logs - scale).sum() + math.exp(log_tail - scale)
    p_wait = math.exp(log_tail - scale) / denom
    rate = c * mu - lam
    return Estimate(
        1.0 - p_wait * math.exp(-rate * horizon), True, None, "service_probability"
    )


def workload(queue, busy, active, service_rate, horizon=None) -> Estimate:
    if queue is None or active is None or service_rate is None:
        return Estimate(None, False, "missing_state_or_rate")
    if active <= 0:
        return Estimate(None, False, "zero_operational_counters")
    if busy is None:
        return Estimate(None, False, "busy_count_unknown")
    if not 0 <= busy <= active or queue < 0 or service_rate <= 0:
        return Estimate(None, False, "invalid_state_or_rate")
    raw = (queue + busy / 2) / (active * service_rate)
    if horizon is None:
        return Estimate(raw, True, None, "workload_point")
    if horizon <= 0:
        return Estimate(None, False, "invalid_horizon")
    return Estimate(
        min(raw, horizon), True, None, "clipped_point_not_restricted_expectation"
    )
