"""Deterministic CSV with strict headers and explicitly nullable fields."""

import csv
import re
from collections.abc import Iterable, Iterator
from dataclasses import fields
from pathlib import Path
from typing import get_args, get_type_hints

from queueless.data.serialization import decode, encode
from queueless.domain import QueueObservation
from queueless.domain.validation import require

OBSERVATION_COLUMNS = tuple(f.name for f in fields(QueueObservation))


class ObservationCSVWriter:
    def __init__(self, path: Path) -> None:
        self.handle = path.open("w", encoding="utf-8", newline="")
        self.writer = csv.DictWriter(
            self.handle, fieldnames=OBSERVATION_COLUMNS, lineterminator="\n"
        )
        self.writer.writeheader()

    def write(self, observations: Iterable[QueueObservation]) -> None:
        for observation in observations:
            self.writer.writerow(encode(observation))

    def close(self) -> None:
        self.handle.close()


def read_csv(path: Path) -> Iterator[QueueObservation]:
    hints = get_type_hints(QueueObservation)
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, strict=True)
        require(
            reader.fieldnames == list(OBSERVATION_COLUMNS),
            "CSV headers/order do not match schema",
        )
        for line, row in enumerate(reader, 2):
            require(
                None not in row and all(v is not None for v in row.values()),
                f"CSV row {line}: wrong field count",
            )
            values = {}
            for name, kind in hints.items():
                cell = row[name]
                args = get_args(kind)
                if cell == "" and type(None) in args:
                    values[name] = None
                elif kind is int or int in args:
                    require(
                        re.fullmatch(r"0|-?[1-9][0-9]*", cell) is not None,
                        f"CSV row {line} {name}: invalid integer",
                    )
                    values[name] = int(cell)
                else:
                    values[name] = cell
            yield decode(QueueObservation, values, f"CSV row {line}")
