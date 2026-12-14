"""Independent run summaries; all-arrival denominators remain visible."""

import numpy as np
import pandas as pd


def run_table(frame: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (scenario, run), g in frame.groupby(["scenario_id", "run_id"], sort=True):
        known = g.wait.dropna()
        correlation = (
            g[["queue", "wait"]].corr(method="spearman").iloc[0, 1]
            if len(known) >= 30
            else np.nan
        )
        rows.append(
            {
                "scenario_id": scenario,
                "run_id": run,
                "family": g.family.iloc[0],
                "variant": g.variant.iloc[0],
                "arrivals": len(g),
                "known": len(known),
                "mean_wait": known.mean(),
                "p95_wait": known.quantile(0.95, interpolation="linear")
                if len(known)
                else np.nan,
                "censored_fraction": (g.status == "waiting").mean(),
                "queue_wait_spearman": correlation,
            }
        )
    return pd.DataFrame(rows)
