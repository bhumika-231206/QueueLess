"""Operational locations and aggregate snapshots, separate from customer events."""

import re
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from queueless.domain.enums import SourceType
from queueless.domain.validation import count, enum_value, require, utc

_SLUG = re.compile(r"^[a-z][a-z0-9_]{0,63}$")


def _uuid4(value: str, field: str) -> None:
    try:
        parsed = UUID(value)
    except (ValueError, AttributeError, TypeError) as exc:
        raise ValueError(f"{field}: expected anonymous UUID4") from exc
    require(parsed.version == 4 and str(parsed) == value, f"{field}: expected UUID4")


@dataclass(frozen=True, kw_only=True)
class OperationalLocation:
    location_id: str
    display_name: str
    timezone_label: str
    configured_counters: int
    is_active: bool
    created_at: datetime
    location_kind: str = "operational"

    def __post_init__(self) -> None:
        require(
            isinstance(self.location_id, str)
            and bool(_SLUG.fullmatch(self.location_id)),
            "invalid location_id",
        )
        require(
            isinstance(self.display_name, str)
            and 1 <= len(self.display_name) <= 120
            and self.display_name == self.display_name.strip()
            and all(ord(char) >= 32 for char in self.display_name),
            "invalid display_name",
        )
        require(
            isinstance(self.timezone_label, str)
            and 1 <= len(self.timezone_label) <= 64
            and self.timezone_label == self.timezone_label.strip(),
            "invalid timezone_label",
        )
        count(self.configured_counters, "configured_counters", minimum=1)
        require(type(self.is_active) is bool, "invalid is_active")
        require(
            self.location_kind in {"operational", "synthetic_demo"},
            "invalid location_kind",
        )
        utc(self.created_at, "created_at")


@dataclass(frozen=True, kw_only=True)
class QueueSnapshot:
    """Anonymous measured aggregate state; never a customer QueueObservation."""

    observation_id: str
    location_id: str
    measured_at: datetime
    ingested_at: datetime
    queue_length: int | None
    operational_counters: int | None
    busy_counters: int | None
    source_type: SourceType
    provenance_ref: str
    measurement_method: str

    def __post_init__(self) -> None:
        _uuid4(self.observation_id, "observation_id")
        _uuid4(self.provenance_ref, "provenance_ref")
        require(
            isinstance(self.location_id, str)
            and bool(_SLUG.fullmatch(self.location_id)),
            "invalid location_id",
        )
        utc(self.measured_at, "measured_at")
        utc(self.ingested_at, "ingested_at")
        require(self.measured_at <= self.ingested_at, "measurement after ingestion")
        for field in ("queue_length", "operational_counters", "busy_counters"):
            value = getattr(self, field)
            if value is not None:
                count(value, field)
        if self.busy_counters is not None:
            require(
                self.operational_counters is not None
                and self.busy_counters <= self.operational_counters,
                "busy counters require sufficient operational counters",
            )
        enum_value(self.source_type, SourceType, "source_type")
        if self.source_type is SourceType.SYNTHETIC:
            require(
                self.measurement_method == "synthetic_demo",
                "synthetic snapshots require demo method",
            )
        else:
            require(
                self.measurement_method in {"manual_count", "system_counter"},
                "real snapshot requires operational measurement method",
            )

    @property
    def measurement_status(self) -> str:
        values = (self.queue_length, self.operational_counters, self.busy_counters)
        if all(value is None for value in values):
            return "unavailable"
        if any(value is None for value in values):
            return "partial"
        return "complete"

    @property
    def missing_measurements(self) -> tuple[str, ...]:
        return tuple(
            field
            for field in ("queue_length", "operational_counters", "busy_counters")
            if getattr(self, field) is None
        )
