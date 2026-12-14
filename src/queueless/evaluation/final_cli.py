"""Dedicated final-test CLI; invoke only after explicit Phase 3D test authorization."""

import argparse
from pathlib import Path

from queueless.evaluation.final import evaluate, frozen_config, verify_identities


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("verify", "evaluate"))
    parser.add_argument("--partition", choices=("id_test", "ood_test"))
    parser.add_argument("--output")
    parser.add_argument("--authorized-test-execution", action="store_true")
    args = parser.parse_args()
    cfg = frozen_config()
    if args.command == "verify":
        verify_identities(cfg)
        print("Frozen identities verified; no outcomes decoded")
        return
    if not args.partition or not args.output or not args.authorized_test_execution:
        parser.error(
            "evaluation needs partition, new output, and explicit authorization flag"
        )
    evaluate(args.partition, authorized=True, output=Path(args.output))


if __name__ == "__main__":
    main()
