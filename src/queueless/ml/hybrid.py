"""Fold-safe baseline plus residual estimator for restricted arrival waits."""

import numpy as np

from queueless.evaluation.baselines import GlobalBaseline, GroupBaseline, workload
from queueless.ml.contracts import bounded
from queueless.ml.features import RAW
from queueless.ml.pipelines import pipeline
from queueless.ml.splits import assign_folds


class SelectedBaseline:
    def __init__(self, name):
        self.name = name

    def fit(self, frame):
        if self.name == "queue_state":
            self.global_mean = GlobalBaseline().fit(frame)
            self.group = GroupBaseline(("queue",), minimum=30).fit(frame)
        elif self.name == "workload":
            service = frame.service.dropna()
            if service.empty or service.mean() <= 0:
                raise ValueError("no valid training service durations")
            self.mu = 1 / float(service.mean())
        else:
            raise ValueError("unsupported baseline")
        return self

    def predict(self, frame):
        if self.name == "queue_state":
            return self.group.predict(frame, self.global_mean.value)[0]

        def clean(value):
            return None if value is None or not np.isfinite(value) else value

        return np.asarray(
            [
                estimate.value if estimate.available else np.nan
                for row in frame.itertuples()
                for estimate in [
                    workload(
                        clean(row.queue),
                        clean(row.busy),
                        clean(row.active),
                        self.mu,
                        15,
                    )
                ]
            ]
        )


class ResidualHybrid:
    def __init__(self, baseline_name: str, candidate: dict, seed: int):
        if baseline_name not in ("workload", "queue_state"):
            raise ValueError("unsupported residual baseline")
        self.baseline_name = baseline_name
        self.candidate = candidate
        self.seed = seed

    def fit(self, frame, inner_folds: int = 4):
        if frame.run_id.nunique() < inner_folds:
            raise ValueError("insufficient independent runs")
        mapping = assign_folds(frame, self.seed, inner_folds)
        folds = frame.run_id.map(mapping).to_numpy()
        y = frame.y15.to_numpy(float)
        residual = np.full(len(frame), np.nan)
        for k in range(inner_folds):
            fit_rows = folds != k
            held = folds == k
            baseline = SelectedBaseline(self.baseline_name).fit(frame.loc[fit_rows])
            prediction = baseline.predict(frame.loc[held])
            residual[held] = y[held] - prediction
        eligible = np.isfinite(residual)
        if not eligible.any():
            raise ValueError("no supported residual targets")
        self.residual_model = pipeline(self.candidate, self.seed).fit(
            frame.loc[eligible, RAW], residual[eligible]
        )
        self.baseline = SelectedBaseline(self.baseline_name).fit(frame)
        self.fit_rows_ = int(eligible.sum())
        return self

    def predict_parts(self, frame):
        base = self.baseline.predict(frame)
        raw_residual = self.residual_model.predict(frame.loc[:, RAW])
        raw = base + raw_residual
        supported = np.isfinite(base)
        if not np.isfinite(raw_residual).all():
            raise ValueError("nonfinite residual predictions")
        result, _ = bounded(np.where(supported, raw, 0), 15)
        result[~supported] = np.nan
        clip = (
            float(np.mean((raw[supported] < 0) | (raw[supported] > 15)))
            if supported.any()
            else None
        )
        return result, clip

    def predict(self, frame):
        return self.predict_parts(frame)[0]
