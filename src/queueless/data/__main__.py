"""Dataset pipeline CLI. Full research generation is intentionally disabled."""

import argparse
import json
from pathlib import Path

from queueless.data.bundle import validate_bundle
from queueless.data.configuration import load_config
from queueless.data.generation import generate
from queueless.data.manifests import checked_manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    generation = subparsers.add_parser("generate")
    generation.add_argument("--config", type=Path, required=True)
    generation.add_argument("--output", type=Path, required=True)
    for name in ("validate", "inspect", "quality"):
        subparsers.add_parser(name).add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.command == "generate":
        result = generate(load_config(args.config), args.output)
        print(
            json.dumps(
                {
                    "dataset": result["configuration"]["dataset_id"],
                    "record_count": result["record_count"],
                    "logical_digest": result["logical_digest"],
                    "performance": result["performance"],
                },
                indent=2,
            )
        )
    elif args.command == "inspect":
        manifest = checked_manifest(args.directory)
        print(
            json.dumps(
                {
                    "dataset": manifest["configuration"]["dataset_id"],
                    "profile": manifest["configuration"]["profile"],
                    "source_type": manifest["provenance"]["source_type"],
                    "record_count": manifest["record_count"],
                    "runs": len(manifest["runs"]),
                    "configurations": len(manifest["configuration"]["scenarios"]),
                    "logical_digest": manifest["logical_digest"],
                    "limitations": manifest["limitations"],
                },
                indent=2,
            )
        )
    else:
        result = validate_bundle(args.directory)
        print(
            json.dumps(
                result if args.command == "validate" else result["quality"], indent=2
            )
        )


if __name__ == "__main__":
    main()
