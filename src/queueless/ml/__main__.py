"""Run the approved frozen standalone-ML experiment."""

import argparse
import os
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices=("run", "cv", "_worker", "inspect-artifact", "evaluate", "benchmark"),
    )
    parser.add_argument("--output", default="artifacts/ml/phase3b_v1")
    parser.add_argument("--artifact")
    parser.add_argument("--cv-only", action="store_true")
    parser.add_argument("--spent-seconds", type=float, default=0)
    parser.add_argument("--trusted-local", action="store_true")
    args = parser.parse_args()
    if args.command == "inspect-artifact":
        from queueless.data.serialization import read_json

        print(read_json(Path(args.artifact).with_suffix(".json")))
        return
    for name in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
    ):
        os.environ[name] = "2"
    if args.command == "_worker":
        from queueless.ml.training import execute

        execute(Path(args.output), args.cv_only, args.spent_seconds)
        return
    if args.command in ("evaluate", "benchmark"):
        import json

        from queueless.ml.inference import benchmark, replay

        action = replay if args.command == "evaluate" else benchmark
        print(json.dumps(action(Path(args.output), args.trusted_local), indent=2))
        return
    import psutil

    from queueless.data.serialization import write_json
    from queueless.ml.contracts import config

    cmd = [sys.executable, "-m", "queueless.ml", "_worker", "--output", args.output]
    if not 0 <= args.spent_seconds < config()["budget_seconds"]:
        raise ValueError("experiment budget unavailable")
    cmd.extend(["--spent-seconds", str(args.spent_seconds)])
    if args.command == "cv":
        cmd.append("--cv-only")
    child = subprocess.Popen(cmd)
    try:
        code = child.wait(timeout=config()["budget_seconds"] - args.spent_seconds)
    except subprocess.TimeoutExpired:
        process = psutil.Process(child.pid)
        for descendant in process.children(recursive=True):
            descendant.kill()
        process.kill()
        write_json(
            Path(args.output) / "incomplete.json",
            {"reason": "two-hour experiment budget exceeded"},
        )
        raise SystemExit(2) from None
    raise SystemExit(code)


if __name__ == "__main__":
    main()
