"""Split-calibrated bounded intervals for restricted Y15."""

import numpy as np

from queueless.ml.contracts import bounded
from queueless.ml.features import RAW


def conformal_radius(actual, predicted, coverage: float) -> float:
    if not 0 < coverage < 1:
        raise ValueError("nominal coverage must be between zero and one")
    y, p = np.asarray(actual, float), np.asarray(predicted, float)
    if y.shape != p.shape or not len(y) or not (np.isfinite(y) & np.isfinite(p)).all():
        raise ValueError("calibration requires aligned, scoreable finite pairs")
    if ((y < 0) | (y > 15)).any():
        raise ValueError("invalid restricted target")
    rank = int(np.ceil((len(y) + 1) * coverage))
    scores = np.sort(np.abs(y - p))
    return float(scores[min(rank, len(scores)) - 1])


class RestrictedInterval:
    def __init__(self, point_model, radius: float):
        if not np.isfinite(radius) or radius < 0:
            raise ValueError("invalid radius")
        self.point_model = point_model
        self.radius = float(radius)

    def predict(self, frame):
        point = bounded(self.point_model.predict(frame.loc[:, RAW]), 15)[0]
        return np.column_stack(
            (np.maximum(0, point - self.radius), np.minimum(15, point + self.radius))
        )
