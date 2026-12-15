"""Transport contracts; no inference or database behavior lives here."""

from datetime import UTC, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import (
    UUID4,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

Count = Annotated[int, Field(ge=0, strict=True)]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class HealthResponse(StrictModel):
    status: Literal["alive"] = "alive"


class ReadinessResponse(StrictModel):
    status: Literal["not_ready", "ready"]
    model_available: bool
    database_available: bool


class ApiError(StrictModel):
    code: str
    message: str
    request_id: str
    details: dict[str, bool] | None = None


class PredictionRequest(StrictModel):
    arrival_time: datetime
    queue_length_at_arrival: Count | None = None
    active_counters: Count | None = None
    busy_counters_at_arrival: Count | None = None

    @field_validator("arrival_time")
    @classmethod
    def utc_arrival(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("arrival_time must be timezone-aware UTC")
        if value.utcoffset().total_seconds() != 0:
            raise ValueError("arrival_time must have UTC offset")
        return value.astimezone(UTC)

    @model_validator(mode="after")
    def valid_capacity(self) -> "PredictionRequest":
        if self.busy_counters_at_arrival is not None and (
            self.active_counters is None
            or self.busy_counters_at_arrival > self.active_counters
        ):
            raise ValueError("busy counters require sufficient known active counters")
        return self


class BatchPredictionRequest(StrictModel):
    items: list[PredictionRequest] = Field(min_length=1, max_length=1000)


class PredictionResponse(StrictModel):
    prediction_available: Literal[True] = True
    target: Literal["restricted_wait_minutes_15"] = "restricted_wait_minutes_15"
    unrestricted_wait_minutes: None = None
    standalone_xgboost: "PointEstimate"
    interval: "IntervalEstimate"
    service_probabilities: "ServiceProbabilities | None"
    probability_availability: "ProbabilityAvailability"
    standalone_probability_consistency: "ConsistencyStatus"
    interval_probability_consistency: "ConsistencyStatus"
    feature_version: str
    missing_measurements: list[str]
    limitations: list[str]
    source_scope: Literal["synthetic_research"] = "synthetic_research"


class BatchPredictionResponse(StrictModel):
    items: list[PredictionResponse]


class ModelMetadataResponse(StrictModel):
    model_available: bool
    protocol_version: Literal["phase3d-v1"] = "phase3d-v1"
    feature_version: str
    feature_sha256: str
    models: list["ModelIdentity"]
    limitations: list[str]
    evidence_scope: Literal["synthetic_research"] = "synthetic_research"


class ModelIdentity(StrictModel):
    model_id: str
    artifact_sha256: str
    role: Literal[
        "restricted_point", "interval_point_and_bounds", "service_probabilities"
    ]


class PointEstimate(StrictModel):
    model_id: str
    artifact_sha256: str
    restricted_wait_minutes_15: float = Field(ge=0, le=15)


class IntervalEstimate(StrictModel):
    point_model_id: str
    artifact_sha256: str
    point_restricted_wait_minutes_15: float = Field(ge=0, le=15)
    lower_minutes: float = Field(ge=0, le=15)
    upper_minutes: float = Field(ge=0, le=15)
    nominal_coverage: Literal[0.9] = 0.9


class ServiceProbabilities(StrictModel):
    model_id: str
    artifact_sha256: str
    service_within_5: float = Field(ge=0, le=1)
    service_within_15: float = Field(ge=0, le=1)
    service_within_30: float = Field(ge=0, le=1)


class ProbabilityAvailability(StrictModel):
    status: Literal["available", "withheld"]
    reason: (
        Literal[
            "probability_output_unavailable",
            "invalid_probability_output",
            "nonmonotonic_probability_output",
            "standalone_point_incompatible",
        ]
        | None
    )


class ConsistencyStatus(StrictModel):
    status: Literal["compatible", "incompatible", "unavailable"]
    reason: str | None


class LocationResponse(StrictModel):
    location_id: str
    display_name: str
    timezone_label: str
    configured_counters: int
    is_active: bool
    location_kind: Literal["operational", "synthetic_demo"]
    created_at: datetime


class AggregateObservationRequest(StrictModel):
    observation_id: UUID4
    location_id: str = Field(pattern=r"^[a-z][a-z0-9_]{0,63}$")
    measured_at: datetime
    queue_length: Count | None = None
    operational_counters: Count | None = None
    busy_counters: Count | None = None
    source_type: Literal["real"]
    provenance_ref: UUID4
    measurement_method: Literal["manual_count", "system_counter"]

    @field_validator("observation_id", "provenance_ref", mode="before")
    @classmethod
    def canonical_anonymous_id(cls, value: object) -> object:
        if not isinstance(value, str):
            raise ValueError("anonymous identifiers must be canonical UUID4 strings")
        try:
            parsed = UUID(value)
        except ValueError as exc:
            raise ValueError(
                "anonymous identifiers must be canonical UUID4 strings"
            ) from exc
        if parsed.version != 4 or str(parsed) != value:
            raise ValueError("anonymous identifiers must be canonical UUID4 strings")
        return value

    @field_validator("measured_at", mode="before")
    @classmethod
    def timestamp_string(cls, value: object) -> object:
        if not isinstance(value, str):
            raise ValueError("measured_at must be an ISO 8601 UTC string")
        return value

    @field_validator("measured_at")
    @classmethod
    def utc_measured(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("measured_at must be timezone-aware UTC")
        if value.utcoffset().total_seconds() != 0:
            raise ValueError("measured_at must have UTC offset")
        return value.astimezone(UTC)

    @model_validator(mode="after")
    def valid_capacity(self) -> "AggregateObservationRequest":
        if self.busy_counters is not None and (
            self.operational_counters is None
            or self.busy_counters > self.operational_counters
        ):
            raise ValueError("busy counters require sufficient operational counters")
        return self


class AggregateObservationResponse(StrictModel):
    observation_id: str
    location_id: str
    measured_at: datetime
    ingested_at: datetime
    queue_length: int | None
    operational_counters: int | None
    busy_counters: int | None
    source_type: Literal["real", "synthetic"]
    provenance_ref: str
    measurement_method: Literal["manual_count", "system_counter", "synthetic_demo"]
    measurement_status: Literal["complete", "partial", "unavailable"]


class QueueStatusResponse(StrictModel):
    location_id: str
    location_kind: Literal["operational", "synthetic_demo"]
    checked_at: datetime
    latest: AggregateObservationResponse | None
    measurement_age_seconds: float | None = Field(ge=0)
    freshness_status: Literal[
        "fresh",
        "stale",
        "partial",
        "missing",
        "synthetic_demo",
        "clock_skew",
        "unavailable",
    ]
    missing_measurements: list[str]


class SummaryStats(StrictModel):
    mean: float | None
    median: float | None
    maximum: int | None


class AnalyticsBucket(StrictModel):
    start: datetime
    end: datetime
    measurement_count: int
    queue_measurement_count: int
    queue_length: SummaryStats


class AnalyticsResponse(StrictModel):
    location_id: str
    source_type: Literal["real", "synthetic"]
    window_start: datetime
    window_end: datetime
    bucket_minutes: int
    measurement_count: int
    occupied_bucket_count: int
    bucket_count: int
    queue_length: SummaryStats
    operational_counters: SummaryStats
    busy_counters: SummaryStats
    mean_counter_utilization: float | None
    utilization_measurement_count: int
    missing_measurement_counts: dict[str, int]
    measurement_status_counts: dict[str, int]
    method_counts: dict[str, int]
    provenance_counts: dict[str, int]
    buckets: list[AnalyticsBucket]
    peak_periods: list[AnalyticsBucket]
    time_weighted_queue_length: None
    actual_wait_minutes: None
    throughput: None
    arrival_rate: None
    statistics_weighting: Literal["per_observation"]
    generated_at: datetime
