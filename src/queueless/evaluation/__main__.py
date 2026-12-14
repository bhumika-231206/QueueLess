"""Run training-only mathematical baseline evaluation."""

import argparse
import json

from queueless.analysis.contracts import ROOT
from queueless.data.serialization import write_json
from queueless.evaluation.runner import evaluate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validation", action="store_true")
    parser.add_argument("--purpose", default="primary evaluation")
    args = parser.parse_args()
    partition = "validation" if args.validation else "train"
    report = evaluate(partition, args.purpose)
    target = ROOT / f"artifacts/evaluation/{partition}/summary.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    write_json(target, report)
    print(
        json.dumps(
            {"path": str(target), "rows": report["rows"], "partition": partition},
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
