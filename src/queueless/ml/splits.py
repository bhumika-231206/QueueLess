"""Whole-run folds balanced by configuration using metadata only."""

import numpy as np
import pandas as pd


def assign_folds(runs: pd.DataFrame, seed: int, folds: int = 5) -> dict[str, int]:
    runs = runs[["run_id", "scenario_id"]].drop_duplicates()
    if runs.run_id.duplicated().any():
        raise ValueError("run belongs to multiple configurations")
    rng = np.random.default_rng(seed)
    mapping = {}
    for _, group in runs.groupby("scenario_id", sort=True):
        ids = sorted(group.run_id)
        if len(ids) < folds:
            raise ValueError("insufficient runs per configuration")
        for i, run in enumerate(rng.permutation(ids)):
            mapping[str(run)] = i % folds
    return mapping


def subset_runs(frame: pd.DataFrame, fraction: float, seed: int) -> set[str]:
    rng = np.random.default_rng(seed)
    result = set()
    for _, g in (
        frame[["run_id", "scenario_id"]]
        .drop_duplicates()
        .groupby("scenario_id", sort=True)
    ):
        ids = sorted(g.run_id)
        result.update(rng.permutation(ids)[: max(1, int(len(ids) * fraction))])
    return result
