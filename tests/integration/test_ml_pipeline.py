import numpy as np
import pandas as pd

from queueless.evaluation.comparison import report
from queueless.evaluation.targets import construct
from queueless.ml.artifacts import predict_artifact, save_verified
from queueless.ml.baselines import BaselineBundle
from queueless.ml.pipelines import pipeline
from queueless.ml.splits import assign_folds


def test_small_grouped_fit_evaluation_and_reload(tmp_path):
    rows = []
    for run in range(10):
        for q in range(5):
            rows.append(
                dict(
                    run_id=f"r{run}",
                    scenario_id="a" if run < 5 else "b",
                    queue=q,
                    active=2,
                    busy=2,
                    minute_of_day=600 + q,
                    potential_followup=30,
                    wait=float(q),
                    service=2.0,
                    status="completed",
                    censor_duration=np.nan,
                    run_duration_minutes=60,
                )
            )
    frame = construct(pd.DataFrame(rows))
    folds = assign_folds(frame, 9)
    fit = frame.run_id.map(folds) != 0
    model = pipeline({"family": "ridge", "params": {"alpha": 1}}, 9).fit(
        frame.loc[fit], frame.loc[fit, "y15"]
    )
    predictions = model.predict(frame.loc[~fit])
    result = report(frame.loc[~fit].reset_index(drop=True), "y15", predictions)
    assert result["customer_weighted"]["n"] == 10
    path = tmp_path / "model.joblib"
    assert save_verified(model, frame.loc[~fit], path, {})["reload_equal"]
    assert np.isfinite(
        predict_artifact(path, frame.loc[~fit], trusted_local=True)
    ).all()
    baseline = BaselineBundle().fit(frame.loc[fit])
    assert save_verified(baseline, frame.loc[~fit], tmp_path / "baseline.joblib", {})[
        "reload_equal"
    ]
