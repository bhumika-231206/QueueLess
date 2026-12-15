"""The optional operational demo history is fixed, fictional and isolated."""

import pytest

from queueless.domain.enums import SourceType
from queueless.storage.__main__ import demo_history_records, demo_records
from queueless.storage.sqlite import DuplicateRecordError, SQLiteOperationalRepository


def test_demo_history_is_deterministic_and_preserves_fixed_demo(tmp_path):
    original = demo_records()
    location, snapshots = demo_history_records()
    assert (location, snapshots) == demo_history_records()
    assert demo_records() == original
    assert location.location_id != original[0].location_id
    assert len(snapshots) == 20
    assert {snapshot.source_type for snapshot in snapshots} == {SourceType.SYNTHETIC}
    assert {snapshot.measurement_method for snapshot in snapshots} == {"synthetic_demo"}
    assert {snapshot.measurement_status for snapshot in snapshots} == {
        "complete",
        "partial",
        "unavailable",
    }
    repository = SQLiteOperationalRepository(tmp_path / "demo.sqlite3")
    repository.initialize()
    repository.seed_demo(location, snapshots)
    assert repository.latest_snapshot(location.location_id) == snapshots[-1]
    assert (
        len(
            repository.snapshots_between(
                location.location_id,
                SourceType.SYNTHETIC,
                snapshots[0].measured_at,
                snapshots[-1].ingested_at,
                100,
            )
        )
        == 20
    )
    with pytest.raises(DuplicateRecordError):
        repository.seed_demo(location, snapshots)
