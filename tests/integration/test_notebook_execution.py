import json
import sys
from pathlib import Path

import nbformat
from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpecManager
from nbclient import NotebookClient


def test_four_portable_research_notebooks():
    paths = list(Path("notebooks").glob("*.ipynb"))
    assert len(paths) == 4
    for path in paths:
        notebook = nbformat.read(path, as_version=4)
        nbformat.validate(notebook)
        code = "\n".join(c.source for c in notebook.cells if c.cell_type == "code")
        assert "load(Scope())" in code and "C:\\Users" not in code
        assert all(
            not c.get("outputs") for c in notebook.cells if c.cell_type == "code"
        )


def test_local_clean_kernel_replay(tmp_path):
    kernels = tmp_path / "kernels" / "queueless"
    kernels.mkdir(parents=True)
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
                "display_name": "test",
                "language": "python",
            }
        )
    )
    outputs = []
    for _ in range(2):
        nb = nbformat.v4.new_notebook(
            cells=[
                nbformat.v4.new_code_cell(
                    "from queueless.analysis.inference import bootstrap_mean\nprint(bootstrap_mean(range(15), seed=123))"
                )
            ]
        )
        km = KernelManager(
            kernel_name="queueless",
            kernel_spec_manager=KernelSpecManager(kernel_dirs=[str(kernels.parent)]),
        )
        try:
            NotebookClient(nb, km=km, timeout=120).execute()
        finally:
            if km.has_kernel:
                km.shutdown_kernel(now=True)
        outputs.append(nb.cells[0].outputs)
    assert outputs[0] == outputs[1]
