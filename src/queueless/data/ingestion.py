"""Privacy-minimizing real-observation adapter; no records are invented or collected."""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from queueless.data.csv_io import read_csv
from queueless.data.validation import validate_dataset
from queueless.domain import (
    DatasetProvenance,
    QueueLocationConfig,
    QueueObservation,
    SourceType,
)
from queueless.domain.validation import identifier, number, require, utc


@dataclass(frozen=True, kw_only=True)
class CollectionSession:
    session_id: str
    location_id: str
    start_time: datetime
    end_time: datetime
    timestamp_precision_seconds: float
    procedure_version: str
    permission_reference: str

    def __post_init__(self) -> None:
        for name in (
            "session_id",
            "location_id",
            "procedure_version",
            "permission_reference",
        ):
            identifier(getattr(self, name), name)
        utc(self.start_time, "start_time")
        utc(self.end_time, "end_time")
        require(self.end_time > self.start_time, "invalid collection session window")
        number(
            self.timestamp_precision_seconds,
            "timestamp_precision_seconds",
            positive=True,
        )


@dataclass(frozen=True)
class IngestedSession:
    session: CollectionSession
    observations: tuple[QueueObservation, ...]
    provenance: DatasetProvenance


def ingest_real_csv(
    path: Path,
    *,
    session: CollectionSession,
    location: QueueLocationConfig,
    created_at: datetime,
) -> IngestedSession:
    require(session.location_id == location.location_id, "session location mismatch")
    rows = tuple(read_csv(path))
    for row in rows:
        require(
            row.source_type is SourceType.REAL,
            "real ingestion rejects synthetic source",
        )
        require(
            session.start_time
            <= row.arrival_time
            <= row.observation_end_time
            <= session.end_time,
            "observation outside collection session",
        )
    provenance = DatasetProvenance(
        dataset_id=f"session:{session.session_id}",
        source_type=SourceType.REAL,
        created_at=created_at,
        method=f"Collection procedure {session.procedure_version}; session {session.session_id}",
        privacy_note="Anonymous event measurements; no personal identifiers required",
    )
    validate_dataset(rows, provenance=provenance, locations=(location,))
    return IngestedSession(session, rows, provenance)
