"""Current-arrival inference orchestration with causal feature construction."""

from dataclasses import dataclass
from datetime import datetime

import pandas as pd

from queueless.ml.features import FEATURE_VERSION
from queueless.ml.serving import EXPECTED_HASHES, FrozenModels

POINT_ID = "phase3b_v1_standalone_xgboost"
INTERVAL_ID = "phase3c_stage3_v1_interval_point"
SURVIVAL_ID = "phase3c_stage4_v1_coherent_survival"


class UnsupportedArrivalState(ValueError):
    """The frozen research models should not be used for this arrival state."""


@dataclass(frozen=True, slots=True)
class ArrivalState:
    arrival_time: datetime
    queue: int | None
    active: int | None
    busy: int | None

    def __post_init__(self) -> None:
        if (
            not isinstance(self.arrival_time, datetime)
            or self.arrival_time.tzinfo is None
            or self.arrival_time.utcoffset() is None
            or self.arrival_time.utcoffset().total_seconds() != 0
        ):
            raise ValueError("arrival time must be UTC")
        for count in (self.queue, self.active, self.busy):
            if count is not None and (
                isinstance(count, bool) or not isinstance(count, int) or count < 0
            ):
                raise ValueError("arrival counts must be nonnegative integers")
        if self.busy is not None and (self.active is None or self.busy > self.active):
            raise ValueError("busy count requires sufficient known active capacity")


@dataclass(frozen=True, slots=True)
class PredictionResult:
    point_minutes: float
    interval_point_minutes: float
    lower_minutes: float
    upper_minutes: float
    probability_5: float
    probability_15: float
    probability_30: float
    missing_measurements: tuple[str, ...]


class PredictionService:
    def __init__(self, models: FrozenModels):
        self.models = models

    @property
    def identities(self) -> dict[str, str]:
        return EXPECTED_HASHES.copy()

    @property
    def feature_version(self) -> str:
        return FEATURE_VERSION

    def predict(self, states: list[ArrivalState]) -> list[PredictionResult]:
        if not states:
            raise ValueError("empty prediction batch")
        if any(state.active == 0 for state in states):
            raise UnsupportedArrivalState("zero operational counters are unsupported")
        rows = [
            {
                "queue": state.queue,
                "active": state.active,
                "busy": state.busy,
                "minute_of_day": (
                    state.arrival_time.hour * 60
                    + state.arrival_time.minute
                    + state.arrival_time.second / 60
                ),
            }
            for state in states
        ]
        frame = pd.DataFrame.from_records(rows)
        point, interval_point, bounds, probabilities = self.models.predict(frame)
        return [
            PredictionResult(
                point_minutes=float(point[i]),
                interval_point_minutes=float(interval_point[i]),
                lower_minutes=float(bounds[i, 0]),
                upper_minutes=float(bounds[i, 1]),
                probability_5=float(probabilities[i, 0]),
                probability_15=float(probabilities[i, 1]),
                probability_30=float(probabilities[i, 2]),
                missing_measurements=tuple(
                    label
                    for label, value in (
                        ("queue_length_at_arrival", state.queue),
                        ("active_counters", state.active),
                        ("busy_counters_at_arrival", state.busy),
                    )
                    if value is None
                ),
            )
            for i, state in enumerate(states)
        ]
