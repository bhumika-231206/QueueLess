"""Complete fold-local preprocessing and CPU estimator factories."""

import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, LogisticRegression, Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor

from queueless.ml.features import ArrivalTransformer


class DeterministicForest(RandomForestRegressor):
    """Fit with the configured CPU budget; sum tree predictions serially."""

    def fit(self, X, y, sample_weight=None):
        super().fit(X, y, sample_weight=sample_weight)
        self.n_jobs = 1
        return self


def pipeline(candidate: dict, seed: int, ablation: str | None = None) -> Pipeline:
    family = candidate["family"]
    params = candidate["params"]
    factories = {
        "linear": lambda: LinearRegression(**params),
        "ridge": lambda: Ridge(**params),
        "forest": lambda: DeterministicForest(random_state=seed, n_jobs=2, **params),
        "xgboost": lambda: XGBRegressor(
            random_state=seed,
            n_jobs=2,
            tree_method="hist",
            device="cpu",
            objective="reg:squarederror",
            **params,
        ),
    }
    return Pipeline(
        [
            ("arrival", ArrivalTransformer(ablation)),
            ("impute", SimpleImputer(strategy="median", keep_empty_features=True)),
            (
                "scale",
                StandardScaler() if family in ("linear", "ridge") else "passthrough",
            ),
            ("model", factories[family]()),
        ]
    )


def probability_pipeline(labels, seed: int) -> Pipeline:
    estimator = (
        DummyClassifier(strategy="prior")
        if len(np.unique(labels)) == 1
        else LogisticRegression(C=1, max_iter=2000, random_state=seed)
    )
    return Pipeline(
        [
            ("arrival", ArrivalTransformer()),
            ("impute", SimpleImputer(strategy="median", keep_empty_features=True)),
            ("scale", StandardScaler()),
            ("model", estimator),
        ]
    )


def probability(model, X) -> np.ndarray:
    classes = list(model.named_steps["model"].classes_)
    if 1 not in classes:
        return np.zeros(len(X))
    return model.predict_proba(X)[:, classes.index(1)]
