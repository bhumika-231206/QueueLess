"""Disposable, explicitly seeded synthetic backend for Playwright only."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

import uvicorn


def main() -> None:
    workspace = Path(__file__).resolve().parents[3]
    if not os.environ.get("QUEUELESS_API_OPERATOR_TOKEN"):
        raise RuntimeError("Playwright backend requires a test-only operator token")
    with tempfile.TemporaryDirectory(
        prefix="queueless-e2e-", dir=workspace / ".venv"
    ) as temporary:
        database = Path(temporary) / "demo.sqlite3"
        for action in ("init", "seed-demo"):
            subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "queueless.storage",
                    "--database",
                    str(database),
                    action,
                ],
                cwd=workspace,
                check=True,
                capture_output=True,
                text=True,
            )
        os.environ["QUEUELESS_API_DB_PATH"] = str(database)
        uvicorn.run(
            "queueless.api.app:app",
            host="127.0.0.1",
            port=8013,
            log_level="warning",
            access_log=False,
        )


if __name__ == "__main__":
    main()
