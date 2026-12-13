"""Explicit categories: callers must parse external strings deliberately."""

from enum import StrEnum

OBSERVATION_SCHEMA_VERSION = "1.0.0"


class SourceType(StrEnum):
    SYNTHETIC = "synthetic"
    REAL = "real"


class OutcomeStatus(StrEnum):
    COMPLETED = "completed"
    WAITING = "waiting"
    IN_SERVICE = "in_service"
    ABANDONED = "abandoned"
    UNKNOWN = "unknown"


class IncompleteReason(StrEnum):
    CLOSING = "closing"
    OBSERVATION_CUTOFF = "observation_cutoff"
    LOST_OBSERVATION = "lost_observation"
    UNMEASURED = "unmeasured"


class ServiceDistribution(StrEnum):
    EXPONENTIAL = "exponential"
    DETERMINISTIC = "deterministic"
    LOGNORMAL = "lognormal"


class ClosingPolicy(StrEnum):
    CENSOR = "censor"
    DRAIN = "drain"


class ScenarioKind(StrEnum):
    NORMAL_WEEKDAY = "normal_weekday"
    LUNCH_RUSH = "lunch_rush"
    QUIET_AFTERNOON = "quiet_afternoon"
    ARRIVAL_BURST = "arrival_burst"
    COUNTER_BREAKDOWN = "counter_breakdown"
    UNDERSTAFFING = "understaffing"
    WEEKEND = "weekend"
