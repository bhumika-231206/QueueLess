"""Scoped training-first analysis command line."""

import argparse
import json
from pathlib import Path

from queueless.analysis.access import verify
from queueless.analysis.contracts import Scope
from queueless.analysis.reporting import run


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("verify")
    report = sub.add_parser("report")
    report.add_argument("--partition", choices=["train", "validation"], default="train")
    report.add_argument("--purpose", default="primary protocol")
    report.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.command == "verify":
        print(json.dumps(verify(), indent=2))
        return
    result = run(Scope(args.partition, args.purpose), args.output)
    print(
        json.dumps(
            {
                "scope": result["scope"],
                "results_digest": result["results_digest"],
                "performance": result["performance"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
