"""Verify the approved editable development installation."""

from importlib.metadata import distribution
from pathlib import Path

import queueless


def test_editable_package_installation() -> None:
    """The installed distribution must import from this workspace's src tree."""
    installed = distribution("queueless")
    assert installed.metadata["Name"] == "queueless"
    assert installed.version
    assert queueless.__file__ is not None
    workspace = Path(__file__).resolve().parents[1]
    expected = workspace / "src" / "queueless" / "__init__.py"
    assert Path(queueless.__file__).resolve() == expected.resolve()
