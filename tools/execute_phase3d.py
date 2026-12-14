"""Time and sample memory for a dedicated, authorized Phase 3D CLI run."""

import argparse
import subprocess
import sys
import time
from pathlib import Path

import psutil

from queueless.data.serialization import write_json


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("partition", choices=("id_test", "ood_test"))
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("refuse to overwrite an evaluation directory")
    command = [
        sys.executable,
        "-m",
        "queueless.evaluation.final_cli",
        "evaluate",
        "--partition",
        args.partition,
        "--output",
        str(args.output),
        "--authorized-test-execution",
    ]
    start = time.perf_counter()
    child = subprocess.Popen(command)
    peak = 0
    while child.poll() is None:
        try:
            process = psutil.Process(child.pid)
            peak = max(
                peak,
                process.memory_info().rss
                + sum(p.memory_info().rss for p in process.children(recursive=True)),
            )
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
        time.sleep(0.1)
    wall = time.perf_counter() - start
    args.output.mkdir(parents=True, exist_ok=True)
    write_json(
        args.output / "execution.json",
        {
            "partition": args.partition,
            "exit_code": child.returncode,
            "wall_seconds": wall,
            "sampled_peak_rss_bytes": peak,
            "sampling_seconds": 0.1,
            "command": command[1:],
        },
    )
    if child.returncode:
        raise SystemExit(child.returncode)
    print(
        f"{args.partition}: success in {wall:.2f} s; peak sampled RSS {peak / 1024**2:.1f} MiB"
    )


if __name__ == "__main__":
    main()
