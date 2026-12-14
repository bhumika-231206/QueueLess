"""Reloadable training-only Phase 3A baseline adapters."""

import numpy as np

from queueless.evaluation.baselines import GlobalBaseline, GroupBaseline, mmc, workload


class BaselineBundle:
    def fit(self, frame):
        self.mean = GlobalBaseline().fit(frame)
        self.median = GlobalBaseline("median").fit(frame)
        self.groups = GroupBaseline(("queue",), minimum=30).fit(frame)
        self.time = GroupBaseline(("time_bin",), minimum=30).fit(
            frame.assign(time_bin=frame.minute_of_day // 60)
        )
        service = frame.service.dropna()
        self.mu = 1 / float(service.mean())
        self.lam = (
            len(frame) / frame.groupby("run_id").run_duration_minutes.first().sum()
        )
        return self

    def predict(self, frame):
        queue, reasons = self.groups.predict(frame, self.mean.value)
        tod, _ = self.time.predict(
            frame.assign(time_bin=frame.minute_of_day // 60), self.mean.value
        )
        result = {
            "queue_state": queue,
            "queue_state_native": np.where([r is None for r in reasons], queue, np.nan),
            "global_mean": self.mean.predict(frame),
            "global_median": self.median.predict(frame),
            "time_of_day": tod,
        }
        estimates = {"workload": [], "mmc": [], "mm1": []}
        for row in frame.itertuples():

            def clean(x):
                return None if x is None or not np.isfinite(x) else x

            estimates["workload"].append(
                workload(
                    clean(row.queue), clean(row.busy), clean(row.active), self.mu, 15
                )
            )
            estimates["mmc"].append(mmc(self.lam, self.mu, clean(row.active), 15))
            estimates["mm1"].append(mmc(self.lam, self.mu, 1, 15))
        reasons = {}
        for name, values in estimates.items():
            result[name] = np.array(
                [v.value if v.available else np.nan for v in values]
            )
            reasons[name] = {}
            for v in values:
                if not v.available:
                    reasons[name][v.reason] = reasons[name].get(v.reason, 0) + 1
        return result, reasons

    @property
    def rates(self):
        return {"lambda": self.lam, "mu": self.mu}
