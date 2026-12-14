"""Execute the frozen Phase 3C residual-only experiment."""

import json

import numpy as np

from queueless.analysis.access import identity
from queueless.analysis.contracts import ROOT
from queueless.data.manifests import file_hash
from queueless.data.serialization import digest, read_json, write_json
from queueless.evaluation.comparison import paired, report
from queueless.evaluation.targets import construct
from queueless.ml.access import load
from queueless.ml.artifacts import predict_artifact, save_verified
from queueless.ml.contracts import feature_identity
from queueless.ml.hybrid import ResidualHybrid


def main():
    config_path = ROOT / "configs/training/phase3c_stage12_v1.json"
    cfg = read_json(config_path)
    prior = ROOT / cfg["control_artifact"]
    prior_protocol = read_json(prior / "protocol.json")
    manifest = identity()
    if prior_protocol["dataset_logical_digest"] != manifest["logical_digest"]:
        raise ValueError("frozen dataset identity mismatch")
    if prior_protocol["feature_digest"] != feature_identity():
        raise ValueError("feature schema mismatch")
    selected = next(
        c
        for c in prior_protocol["configuration"]["candidates"]
        if c["id"] == cfg["phase3b_candidate"]
    )
    output = ROOT / cfg["output"]
    output.mkdir(parents=True, exist_ok=True)
    if (output / "protocol.json").exists():
        raise ValueError("refuse to overwrite experiment")
    protocol = {
        "configuration": cfg,
        "config_sha256": file_hash(config_path),
        "dataset_digest": manifest["logical_digest"],
        "feature_digest": feature_identity(),
        "fold_digest": prior_protocol["fold_digest"],
        "candidate": selected,
        "source_revision": prior_protocol["source"]["revision"],
    }
    write_json(output / "protocol.json", protocol)
    train = construct(load("train")).reset_index(drop=True)
    mapping = prior_protocol["folds"]
    outer = train.run_id.map(mapping).to_numpy()
    if len(train) != 55639 or np.isnan(outer).any():
        raise ValueError("training partition or fold mismatch")
    oof = {}
    models = {}
    for name in cfg["baselines"]:
        values = np.full(len(train), np.nan)
        for k in range(cfg["outer_folds"]):
            held = outer == k
            model = ResidualHybrid(name, selected, cfg["seed"]).fit(
                train.loc[~held].reset_index(drop=True), cfg["inner_folds"]
            )
            values[held] = model.predict(train.loc[held])
        oof[name] = values
        models[name] = ResidualHybrid(name, selected, cfg["seed"]).fit(
            train, cfg["outer_folds"]
        )
    validation = construct(load("validation")).reset_index(drop=True)
    if len(validation) != 9112:
        raise ValueError("validation partition mismatch")
    controls = np.load(prior / "validation_predictions.npz")
    raw_control = controls["xgboost"]
    output_predictions = {}
    results = {
        "protocol_digest": digest(protocol),
        "oof": {},
        "validation": {},
        "comparisons": {},
        "artifacts": {},
        "control": report(validation, "y15", raw_control),
    }
    for name in cfg["baselines"]:
        key = f"{name}_residual"
        model = models[name]
        predictions, clip = model.predict_parts(validation)
        output_predictions[key] = predictions
        results["oof"][key] = report(train, "y15", oof[name])
        results["validation"][key] = {
            "metrics": report(validation, "y15", predictions),
            "clipping_fraction_supported": clip,
        }
        path = output / f"{key}.joblib"
        receipt = save_verified(model, validation, path, protocol)
        if not np.array_equal(
            predict_artifact(path, validation, trusted_local=True),
            predictions,
            equal_nan=True,
        ):
            raise AssertionError("hybrid artifact reload mismatch")
        results["artifacts"][key] = receipt
        for other, control in (("xgboost", raw_control), (name, controls[name])):
            results["comparisons"][f"{key}_minus_{other}"] = paired(
                validation,
                validation.y15,
                predictions,
                control,
                cfg["bootstrap_seed"],
                cfg["bootstrap_replicates"],
            )
    results["comparisons"]["workload_residual_minus_queue_state_residual"] = paired(
        validation,
        validation.y15,
        output_predictions["workload_residual"],
        output_predictions["queue_state_residual"],
        cfg["bootstrap_seed"],
        cfg["bootstrap_replicates"],
    )
    np.savez_compressed(
        output / "oof_predictions.npz", **{f"{k}_residual": v for k, v in oof.items()}
    )
    np.savez_compressed(output / "validation_predictions.npz", **output_predictions)
    write_json(output / "results.json", results)
    write_json(
        output / "digest.json",
        {"sha256": digest({k: v for k, v in results.items() if k != "artifacts"})},
    )
    print(
        json.dumps(
            {
                "oof": {
                    k: v["customer_weighted"]["mae"] for k, v in results["oof"].items()
                },
                "validation": {
                    k: v["metrics"]["customer_weighted"]["mae"]
                    for k, v in results["validation"].items()
                },
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
