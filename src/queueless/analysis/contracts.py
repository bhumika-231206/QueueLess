"""Explicit analysis scope and protocol."""

import hashlib
from dataclasses import dataclass
from pathlib import Path

from queueless.data.serialization import read_json
from queueless.domain.validation import require

ROOT = Path(__file__).resolve().parents[3]
DATASET = ROOT / "data/synthetic/queueless-research-v1"
PROTOCOL = ROOT / "configs/analysis/phase2_v1.json"


@dataclass(frozen=True)
class Scope:
    partition: str = "train"
    purpose: str = "primary protocol"

    def __post_init__(self) -> None:
        require(
            self.partition in ("train", "validation"), "protected analysis partition"
        )
        require(bool(self.purpose.strip()), "analysis purpose required")
        require(
            self.partition != "validation" or self.purpose != "primary protocol",
            "validation requires an explicit protocol-check purpose",
        )


def protocol() -> dict:
    require(
        hashlib.sha256(PROTOCOL.read_text(encoding="utf-8").encode("utf-8")).hexdigest()
        == "0c5781bc475c18a573e080691589d245e7652f4f90491c0f06086ac09b9047e8",
        "frozen protocol changed",
    )
    value = read_json(PROTOCOL)
    require(value["bootstrap_replicates"] == 2000, "frozen bootstrap settings changed")
    return value
