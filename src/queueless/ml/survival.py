"""Discrete conditional hazards for service start, with explicit risk sets."""

import numpy as np
import pandas as pd

from queueless.ml.features import RAW
from queueless.ml.pipelines import probability, probability_pipeline

INTERVALS = ((0, 5), (5, 15), (15, 30))


def risk_set(
    frame: pd.DataFrame, left: int, right: int
) -> tuple[np.ndarray, np.ndarray]:
    if (left, right) not in INTERVALS:
        raise ValueError("unsupported interval")
    valid = frame.status.isin(("completed", "in_service", "waiting")).to_numpy()
    wait = pd.to_numeric(frame.wait, errors="coerce").to_numpy(float)
    censor = pd.to_numeric(frame.censor_duration, errors="coerce").to_numpy(float)
    followup = pd.to_numeric(frame.potential_followup, errors="coerce").to_numpy(float)
    known = np.isfinite(wait)
    waiting = (frame.status == "waiting").to_numpy()
    at_risk = (known & ((wait > left) | ((left == 0) & (wait >= 0)))) | (
        waiting & (censor > left)
    )
    observed = known | (waiting & (censor >= right))
    eligible = valid & (followup >= right) & at_risk & observed
    event = eligible & known & (wait <= right)
    return eligible, event[eligible].astype(int)


class DiscreteSurvival:
    def __init__(self, seed: int):
        self.seed = seed

    def fit(self, frame):
        self.models = []
        self.training_counts = []
        for left, right in INTERVALS:
            mask, labels = risk_set(frame, left, right)
            if not len(labels):
                raise ValueError("empty at-risk training set")
            model = probability_pipeline(labels, self.seed)
            model.fit(frame.loc[mask, RAW], labels)
            self.models.append(model)
            self.training_counts.append(
                {
                    "interval": [left, right],
                    "at_risk": len(labels),
                    "events": int(labels.sum()),
                }
            )
        return self

    def predict(self, frame) -> np.ndarray:
        hazards = np.column_stack(
            [probability(m, frame.loc[:, RAW]) for m in self.models]
        )
        if not np.isfinite(hazards).all() or ((hazards < 0) | (hazards > 1)).any():
            raise ValueError("invalid hazards")
        return 1 - np.cumprod(1 - hazards, axis=1)
