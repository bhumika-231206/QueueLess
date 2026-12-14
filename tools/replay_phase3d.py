"""Recompute frozen predictions from saved artifacts to verify exact final receipts."""

import json

import joblib

from queueless.analysis.contracts import ROOT
from queueless.data.serialization import digest, read_json, write_json
from queueless.evaluation.final import (
    ARTIFACTS,
    frozen_config,
    protected_frame,
    summarize,
)


def main() -> None:
    cfg = frozen_config()
    models = {
        name: joblib.load(ROOT / "artifacts/ml" / path)
        for name, path in ARTIFACTS.items()
    }
    result = {}
    for short, partition in (("id", "id_test"), ("ood", "ood_test")):
        directory = ROOT / "artifacts/evaluation/phase3d" / f"{short}_v1"
        saved = read_json(directory / "results.json")["results"]
        frame = protected_frame(partition, authorized=True, cfg=cfg)
        repeated = summarize(frame, cfg, models)
        if digest(repeated) != digest(saved):
            raise AssertionError(f"{partition} deterministic result replay mismatch")
        result[partition] = {"result_digest": digest(repeated), "exact_replay": True}
    write_json(ROOT / "artifacts/evaluation/phase3d/replay.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
