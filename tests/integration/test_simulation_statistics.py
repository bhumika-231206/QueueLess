import json
import os
from pathlib import Path

import pytest

from queueless.simulation.validation import run_validation

pytestmark = pytest.mark.statistical


@pytest.fixture(scope="module")
def report() -> dict:
    result = run_validation()
    destination = os.environ.get("QUEUELESS_VALIDATION_OUTPUT")
    if destination:
        Path(destination).write_text(
            json.dumps(result, indent=2) + "\n", encoding="utf-8"
        )
    return result


def test_analytical_comparison(report: dict) -> None:
    assert report["all_cohort_waits_known"]
    assert all(result["passed"] for result in report["comparisons"].values()), report[
        "comparisons"
    ]


def test_little_law_with_boundary_correction(report: dict) -> None:
    assert report["little_law"]["passed"], report["little_law"]


def test_warmup_sensitivity(report: dict) -> None:
    assert all(result["passed"] for result in report["warmup_comparisons"].values()), (
        report["warmup_comparisons"]
    )


def test_arrival_and_service_distributions(report: dict) -> None:
    assert all(result["passed"] for result in report["distributions"]["poisson"]), (
        report["distributions"]["poisson"]
    )
    assert all(result["passed"] for result in report["distributions"]["service"]), (
        report["distributions"]["service"]
    )
