"""Execute every research notebook twice with fresh local kernels and compare outputs."""

import json
import sys
from pathlib import Path
from time import perf_counter

import nbformat
from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpecManager
from nbclient import NotebookClient

from queueless.data.serialization import write_json


def numerical_outputs(notebook) -> list:
    return [
        {k: output[k] for k in ("text", "data") if k in output}
        for cell in notebook.cells
        if cell.cell_type == "code"
        for output in cell.get("outputs", [])
        if output.output_type in ("stream", "execute_result")
    ]


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    output = root / "artifacts/analysis/notebooks"
    kernels = output / "kernels/queueless"
    kernels.mkdir(parents=True, exist_ok=True)
    (kernels / "kernel.json").write_text(
        json.dumps(
            {
                "argv": [
                    sys.executable,
                    "-m",
                    "ipykernel_launcher",
                    "-f",
                    "{connection_file}",
                ],
                "display_name": "QueueLess local venv",
                "language": "python",
            }
        )
    )
    records = []
    for path in sorted((root / "notebooks").glob("*.ipynb")):
        outputs = []
        elapsed = []
        for repetition in range(2):
            notebook = nbformat.read(path, as_version=4)
            manager = KernelManager(
                kernel_name="queueless",
                kernel_spec_manager=KernelSpecManager(
                    kernel_dirs=[str(kernels.parent)]
                ),
            )
            start = perf_counter()
            client = NotebookClient(
                notebook,
                km=manager,
                timeout=600,
                resources={"metadata": {"path": str(root)}},
            )
            try:
                client.execute()
            finally:
                if manager.has_kernel:
                    manager.shutdown_kernel(now=True)
            elapsed.append(perf_counter() - start)
            outputs.append(numerical_outputs(notebook))
            nbformat.write(notebook, output / f"{path.stem}-run{repetition + 1}.ipynb")
        if outputs[0] != outputs[1]:
            raise RuntimeError(f"Nondeterministic outputs: {path.name}")
        records.append(
            {
                "notebook": path.name,
                "fresh_kernel_seconds": elapsed,
                "numerical_outputs_equal": True,
            }
        )
        print(records[-1], flush=True)
    write_json(
        output / "execution.json",
        {
            "records": records,
            "total_seconds": sum(sum(r["fresh_kernel_seconds"]) for r in records),
        },
    )


if __name__ == "__main__":
    main()
