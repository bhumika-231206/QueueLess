"""Persistence interface so a future PostgreSQL adapter can share service logic."""

from datetime import datetime
from typing import Protocol

from queueless.domain.enums import SourceType
from queueless.domain.operational import OperationalLocation, QueueSnapshot


class OperationalRepository(Protocol):
    def is_ready(self) -> bool: ...

    def add_location(self, location: OperationalLocation) -> None: ...

    def get_location(self, location_id: str) -> OperationalLocation | None: ...

    def list_locations(self) -> list[OperationalLocation]: ...

    def set_location_active(self, location_id: str, active: bool) -> None: ...

    def add_snapshot(self, snapshot: QueueSnapshot) -> None: ...

    def latest_snapshot(self, location_id: str) -> QueueSnapshot | None: ...

    def snapshots_between(
        self,
        location_id: str,
        source: SourceType,
        start: datetime,
        end: datetime,
        limit: int,
    ) -> list[QueueSnapshot]: ...
