"""Guard the trust boundary encoded in tracked workflow source."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / ".github/workflows"
PIN = re.compile(r"^\s*- uses: actions/[a-z-]+@[0-9a-f]{40}(?:\s|$)", re.MULTILINE)


def test_public_workflow_requires_locked_artifact_free_checks():
    workflow = (WORKFLOWS / "ci.yml").read_text(encoding="utf-8")
    assert "pull_request:" in workflow
    assert "pull_request_target" not in workflow
    assert "permissions:\n  contents: read" in workflow
    assert "persist-credentials: false" in workflow
    assert "--require-hashes -r requirements/windows-py312.lock" in workflow
    assert "-m 'not frozen_artifacts'" in workflow
    assert "docker build --file deploy/backend.Dockerfile" in workflow
    assert "docker build --file deploy/frontend.Dockerfile" in workflow
    assert "secrets." not in workflow
    assert "upload-artifact" not in workflow
    uses = re.findall(r"^\s*- uses: (.+)$", workflow, re.MULTILINE)
    assert len(uses) == 5
    assert len(PIN.findall(workflow)) == len(uses)


def test_trusted_workflow_is_archived_and_cannot_execute():
    assert not (WORKFLOWS / "trusted-verification.yml").exists()
    workflow = (ROOT / "docs/workflows/trusted-verification.yml.txt").read_text(
        encoding="utf-8"
    )
    assert "workflow_dispatch:" in workflow
    assert "pull_request:" not in workflow
    assert "pull_request_target" not in workflow
    assert "github.ref == 'refs/heads/main'" in workflow
    assert "runs-on: [self-hosted, windows, x64, queueless-trusted]" in workflow
    assert "permissions:\n  contents: read" in workflow
    assert "persist-credentials: false" in workflow
    assert "tools/prepare_trusted_ci.py --trusted-root" in workflow
    assert "-m pytest -q" in workflow
    assert "npm.cmd run test:e2e" in workflow
    assert "upload-artifact" not in workflow
    assert "secrets." not in workflow
    uses = re.findall(r"^\s*- uses: (.+)$", workflow, re.MULTILINE)
    assert len(uses) == 3
    assert len(PIN.findall(workflow)) == len(uses)
    for active_workflow in WORKFLOWS.glob("*.yml"):
        assert "self-hosted" not in active_workflow.read_text(encoding="utf-8")
