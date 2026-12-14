"""Read-only location/status routes and authenticated aggregate ingestion."""

from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Query, Request

from queueless.api.contracts import (
    AggregateObservationRequest,
    AggregateObservationResponse,
    AnalyticsResponse,
    ApiError,
    LocationResponse,
    QueueStatusResponse,
)
from queueless.api.errors import error_response
from queueless.domain.enums import SourceType
from queueless.domain.operational import OperationalLocation, QueueSnapshot
from queueless.services.analytics import summarize_snapshots
from queueless.services.queue_status import QueueStatusService
from queueless.storage.sqlite import (
    DuplicateRecordError,
    InactiveLocationError,
    InvalidSnapshotError,
    SQLiteOperationalRepository,
    StorageUnavailableError,
    UnknownLocationError,
)

router = APIRouter(prefix="/api/v1")


def _repository(request: Request) -> SQLiteOperationalRepository | None:
    repository = request.app.state.repository
    request.app.state.database_available = repository.is_ready()
    return repository if request.app.state.database_available else None


def _location_response(location: OperationalLocation) -> LocationResponse:
    return LocationResponse(
        location_id=location.location_id,
        display_name=location.display_name,
        timezone_label=location.timezone_label,
        configured_counters=location.configured_counters,
        is_active=location.is_active,
        location_kind=location.location_kind,
        created_at=location.created_at,
    )


def _snapshot_response(snapshot: QueueSnapshot) -> AggregateObservationResponse:
    return AggregateObservationResponse(
        observation_id=snapshot.observation_id,
        location_id=snapshot.location_id,
        measured_at=snapshot.measured_at,
        ingested_at=snapshot.ingested_at,
        queue_length=snapshot.queue_length,
        operational_counters=snapshot.operational_counters,
        busy_counters=snapshot.busy_counters,
        source_type=snapshot.source_type.value,
        provenance_ref=snapshot.provenance_ref,
        measurement_method=snapshot.measurement_method,
        measurement_status=snapshot.measurement_status,
    )


@router.get(
    "/locations",
    response_model=list[LocationResponse],
    responses={503: {"model": ApiError}},
)
def list_locations(request: Request):
    repository = _repository(request)
    if repository is None:
        return error_response(
            request, 503, "database_unavailable", "Database unavailable"
        )
    try:
        return [_location_response(row) for row in repository.list_locations()]
    except StorageUnavailableError:
        request.app.state.database_available = False
        return error_response(
            request, 503, "database_unavailable", "Database unavailable"
        )


@router.get(
    "/locations/{location_id}",
    response_model=LocationResponse,
    responses={404: {"model": ApiError}, 503: {"model": ApiError}},
)
def get_location(request: Request, location_id: str):
    repository = _repository(request)
    if repository is None:
        return error_response(
            request, 503, "database_unavailable", "Database unavailable"
        )
    try:
        location = repository.get_location(location_id)
    except StorageUnavailableError:
        request.app.state.database_available = False
        return error_response(
            request, 503, "database_unavailable", "Database unavailable"
        )
    if location is None:
        return error_response(request, 404, "unknown_location", "Location not found")
    return _location_response(location)


@router.get(
    "/locations/{location_id}/queue-status",
    response_model=QueueStatusResponse,
    responses={
        404: {"model": ApiError},
        409: {"model": ApiError},
        503: {"model": ApiError},
    },
)
def queue_status(request: Request, location_id: str):
    repository = _repository(request)
    if repository is None:
        return error_response(
            request, 503, "database_unavailable", "Database unavailable"
        )
    try:
        location = repository.get_location(location_id)
        if location is None:
            return error_response(
                request, 404, "unknown_location", "Location not found"
            )
        if not location.is_active:
            return error_response(
                request, 409, "inactive_location", "Location inactive"
            )
        result = QueueStatusService(
            repository, request.app.state.settings.freshness_seconds
        ).for_location(location, datetime.now(UTC))
    except StorageUnavailableError:
        request.app.state.database_available = False
        return error_response(
            request, 503, "database_unavailable", "Database unavailable"
        )
    return QueueStatusResponse(
        location_id=location_id,
        location_kind=location.location_kind,
        checked_at=result.checked_at,
        latest=_snapshot_response(result.latest) if result.latest is not None else None,
        measurement_age_seconds=result.measurement_age_seconds,
        freshness_status=result.freshness_status,
        missing_measurements=list(result.missing_measurements),
    )


@router.get(
    "/locations/{location_id}/analytics",
    response_model=AnalyticsResponse,
    responses={
        401: {"model": ApiError},
        403: {"model": ApiError},
        413: {"model": ApiError},
        503: {"model": ApiError},
    },
)
def historical_analytics(
    request: Request,
    location_id: str,
    start: datetime,
    end: datetime,
    bucket_minutes: int = Query(default=60),
):
    """Aggregate measured snapshots only; authorization precedes query parsing."""
    if (
        start.tzinfo is None
        or end.tzinfo is None
        or start.utcoffset() != timedelta(0)
        or end.utcoffset() != timedelta(0)
        or start >= end
        or end - start > timedelta(days=31)
        or bucket_minutes not in {15, 30, 60}
    ):
        return error_response(request, 422, "invalid_range", "Invalid analytics range")
    if (
        end - start + timedelta(minutes=bucket_minutes) - timedelta(microseconds=1)
    ) // timedelta(minutes=bucket_minutes) > 1000:
        return error_response(request, 413, "analytics_limit", "Too many time buckets")
    repository = _repository(request)
    if repository is None:
        return error_response(
            request, 503, "database_unavailable", "Database unavailable"
        )
    try:
        location = repository.get_location(location_id)
        if location is None:
            return error_response(
                request, 404, "unknown_location", "Location not found"
            )
        source = (
            SourceType.SYNTHETIC
            if location.location_kind == "synthetic_demo"
            else SourceType.REAL
        )
        rows = repository.snapshots_between(location_id, source, start, end, 10001)
    except StorageUnavailableError:
        request.app.state.database_available = False
        return error_response(
            request, 503, "database_unavailable", "Database unavailable"
        )
    if len(rows) > 10000:
        return error_response(request, 413, "analytics_limit", "Too many measurements")
    return AnalyticsResponse(
        location_id=location_id,
        source_type=source.value,
        **summarize_snapshots(rows, start, end, bucket_minutes),
    )


@router.post(
    "/observations",
    response_model=AggregateObservationResponse,
    status_code=201,
    responses={
        401: {"model": ApiError},
        403: {"model": ApiError},
        503: {"model": ApiError},
    },
)
def ingest_observation(request: Request, payload: AggregateObservationRequest):
    # Authorization runs in the outer middleware before body parsing.
    repository = _repository(request)
    if repository is None:
        return error_response(
            request, 503, "database_unavailable", "Database unavailable"
        )
    try:
        snapshot = QueueSnapshot(
            observation_id=str(payload.observation_id),
            location_id=payload.location_id,
            measured_at=payload.measured_at,
            ingested_at=datetime.now(UTC),
            queue_length=payload.queue_length,
            operational_counters=payload.operational_counters,
            busy_counters=payload.busy_counters,
            source_type=SourceType.REAL,
            provenance_ref=str(payload.provenance_ref),
            measurement_method=payload.measurement_method,
        )
        repository.add_snapshot(snapshot)
    except DuplicateRecordError:
        return error_response(
            request, 409, "duplicate_observation", "Observation ID already exists"
        )
    except UnknownLocationError:
        return error_response(request, 404, "unknown_location", "Location not found")
    except InactiveLocationError:
        return error_response(request, 409, "inactive_location", "Location inactive")
    except (InvalidSnapshotError, ValueError):
        return error_response(
            request, 422, "invalid_observation", "Invalid observation"
        )
    except StorageUnavailableError:
        request.app.state.database_available = False
        return error_response(
            request, 503, "database_unavailable", "Database unavailable"
        )
    return _snapshot_response(snapshot)
