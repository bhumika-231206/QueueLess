"""Explicit Arrow schema; no inference or silent timestamp precision changes."""

from collections.abc import Iterable, Iterator
from dataclasses import fields
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import get_args, get_type_hints

import pyarrow as pa
import pyarrow.parquet as pq

from queueless.data.serialization import decode, encode
from queueless.domain import QueueObservation
from queueless.domain.validation import require


def observation_schema() -> pa.Schema:
    columns = []
    for name, kind in get_type_hints(QueueObservation).items():
        args = get_args(kind)
        nullable = type(None) in args
        base = next((a for a in args if a is not type(None)), kind)
        arrow_type = (
            pa.timestamp("us", tz="UTC")
            if base is datetime
            else pa.int64()
            if base is int
            else pa.string()
        )
        columns.append(pa.field(name, arrow_type, nullable=nullable))
    return pa.schema(
        columns,
        metadata={
            b"queueless_observation_schema": b"1.0.0",
            b"serialization": b"1.0.0",
        },
    )


class ObservationParquetWriter:
    def __init__(self, path: Path) -> None:
        self.writer = pq.ParquetWriter(
            path,
            observation_schema(),
            compression="zstd",
            version="2.6",
            use_dictionary=True,
            store_schema=True,
        )

    def write(self, observations: Iterable[QueueObservation]) -> None:
        rows = [
            {f.name: getattr(row, f.name) for f in fields(row)} for row in observations
        ]
        table = pa.Table.from_pylist(rows, schema=observation_schema())
        self.writer.write_table(table, row_group_size=8192)

    def close(self) -> None:
        self.writer.close()


def read_parquet(path: Path) -> Iterator[QueueObservation]:
    with pq.ParquetFile(path) as file:
        require(
            file.schema_arrow.equals(observation_schema(), check_metadata=True),
            "Parquet schema/metadata mismatch",
        )
        for batch in file.iter_batches(batch_size=8192):
            # Decode integer UTC microseconds without requiring an OS timezone DB.
            columns = {}
            for field, column in zip(batch.schema, batch.columns, strict=True):
                if pa.types.is_timestamp(field.type):
                    columns[field.name] = [
                        None
                        if value is None
                        else datetime(1970, 1, 1, tzinfo=UTC)
                        + timedelta(microseconds=value)
                        for value in column.cast(pa.int64()).to_pylist()
                    ]
                else:
                    columns[field.name] = column.to_pylist()
            for values in zip(*columns.values(), strict=True):
                row = dict(zip(columns, values, strict=True))
                yield decode(QueueObservation, encode(row), "Parquet row")
