"""Phase 4A FastAPI application factory and transport concerns."""

import asyncio
import json
import logging
import time
from collections.abc import Callable
from contextlib import asynccontextmanager, suppress
from hmac import compare_digest
from pathlib import Path
from threading import Lock
from uuid import UUID, uuid4

from fastapi import APIRouter, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException

from queueless.api.contracts import (
    ApiError,
    BatchPredictionRequest,
    BatchPredictionResponse,
    ConsistencyStatus,
    HealthResponse,
    IntervalEstimate,
    ModelIdentity,
    ModelMetadataResponse,
    PointEstimate,
    PredictionRequest,
    PredictionResponse,
    ProbabilityAvailability,
    ReadinessResponse,
    ServiceProbabilities,
)
from queueless.api.errors import error_response as _error
from queueless.api.operational import router as operational_router
from queueless.api.settings import Settings
from queueless.ml.contracts import feature_identity
from queueless.ml.serving import (
    ArtifactUnavailableError,
    FrozenModels,
    load_frozen_models,
)
from queueless.services.prediction import (
    INTERVAL_ID,
    POINT_ID,
    SURVIVAL_ID,
    ArrivalState,
    PredictionResult,
    PredictionService,
    UnsupportedArrivalState,
)
from queueless.storage.sqlite import SQLiteOperationalRepository

logger = logging.getLogger("queueless.api")
LIMITATIONS = [
    "Validated only on synthetic research data; no live or real-world accuracy claim.",
    "The restricted 15-minute wait is not an unrestricted waiting-time estimate.",
    "Nominal 90% intervals have conditional undercoverage for nonempty queues; no customer-level or OOD guarantee.",
    "Abandonment is not modeled as a competing event.",
    "Independently trained point and probability models can disagree; a feasibility guard withholds incompatible probabilities but does not establish accuracy.",
]

DATABASE_PROBE_SECONDS = 1.0
DATABASE_MAX_AGE_SECONDS = 3.0


def _database_signature(path: Path) -> tuple[int, int, int, int] | None:
    """Detect replacement or mutation between bounded database probes."""
    try:
        if not path.is_file():
            return None
        stat = path.stat()
    except OSError:
        return None
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns


def _database_current(app: FastAPI) -> bool:
    checked_at = app.state.database_checked_at
    return bool(
        app.state.database_available
        and 0 <= time.monotonic() - checked_at <= DATABASE_MAX_AGE_SECONDS
        and app.state.database_signature
        == _database_signature(app.state.repository.path)
    )


async def _refresh_database(app: FastAPI) -> None:
    try:
        available = await asyncio.to_thread(app.state.repository.is_ready)
    except Exception:
        logger.error(json.dumps({"event": "database_probe_failed"}))
        available = False
    signature = _database_signature(app.state.repository.path) if available else None
    app.state.database_available = available and signature is not None
    app.state.database_signature = signature
    app.state.database_checked_at = time.monotonic()


def _request_id(supplied: str) -> str:
    try:
        parsed = UUID(supplied)
        if parsed.version == 4 and str(parsed) == supplied:
            return supplied
    except (ValueError, AttributeError):
        pass
    return str(uuid4())


def _state(payload: PredictionRequest) -> ArrivalState:
    return ArrivalState(
        arrival_time=payload.arrival_time,
        queue=payload.queue_length_at_arrival,
        active=payload.active_counters,
        busy=payload.busy_counters_at_arrival,
    )


def _response(
    result: PredictionResult, service: PredictionService
) -> PredictionResponse:
    hashes = service.identities
    return PredictionResponse(
        standalone_xgboost=PointEstimate(
            model_id=POINT_ID,
            artifact_sha256=hashes["xgboost"],
            restricted_wait_minutes_15=result.point_minutes,
        ),
        interval=IntervalEstimate(
            point_model_id=INTERVAL_ID,
            artifact_sha256=hashes["interval_point_and_bounds"],
            point_restricted_wait_minutes_15=result.interval_point_minutes,
            lower_minutes=result.lower_minutes,
            upper_minutes=result.upper_minutes,
        ),
        service_probabilities=ServiceProbabilities(
            model_id=SURVIVAL_ID,
            artifact_sha256=hashes["coherent"],
            service_within_5=result.probabilities[0],
            service_within_15=result.probabilities[1],
            service_within_30=result.probabilities[2],
        )
        if result.probabilities is not None
        else None,
        probability_availability=ProbabilityAvailability(
            status=result.probability_status, reason=result.probability_reason
        ),
        standalone_probability_consistency=ConsistencyStatus(
            status=result.standalone_consistency.status,
            reason=result.standalone_consistency.reason,
        ),
        interval_probability_consistency=ConsistencyStatus(
            status=result.interval_consistency.status,
            reason=result.interval_consistency.reason,
        ),
        feature_version=service.feature_version,
        missing_measurements=list(result.missing_measurements),
        limitations=LIMITATIONS,
    )


def create_app(
    settings: Settings | None = None,
    *,
    model_loader: Callable[[], FrozenModels] = load_frozen_models,
    manage_rate_limits: bool = True,
) -> FastAPI:
    """Create an isolated app; load frozen models once during lifespan startup."""
    settings = settings or Settings.from_env()
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
    logger.setLevel(settings.log_level)
    logger.propagate = False

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.model_available = False
        app.state.repository = SQLiteOperationalRepository(settings.database_path)
        app.state.database_available = False
        app.state.database_signature = None
        app.state.database_checked_at = 0.0
        app.state.prediction_service = None
        if settings.load_models:
            try:
                app.state.prediction_service = PredictionService(model_loader())
                app.state.model_available = True
            except (ArtifactUnavailableError, OSError, ValueError, TypeError):
                logger.error(json.dumps({"event": "model_startup_failed"}))
        await _refresh_database(app)

        async def monitor_database() -> None:
            while True:
                await asyncio.sleep(DATABASE_PROBE_SECONDS)
                await _refresh_database(app)

        monitor = asyncio.create_task(monitor_database())
        try:
            yield
        finally:
            monitor.cancel()
            with suppress(asyncio.CancelledError):
                await monitor
            app.state.prediction_service = None
            app.state.model_available = False
            app.state.database_available = False

    app = FastAPI(
        title="QueueLess API",
        version="0.1.0",
        lifespan=lifespan,
        openapi_url="/openapi.json" if settings.openapi_enabled else None,
        docs_url="/docs" if settings.openapi_enabled else None,
        redoc_url=None,
    )
    app.state.settings = settings
    rate_lock = Lock()
    rate_windows: dict[str, tuple[float, int]] = {}
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "X-Request-ID", "Authorization"],
    )

    @app.middleware("http")
    async def request_context(request: Request, call_next):
        supplied = request.headers.get("x-request-id", "")
        request.state.request_id = _request_id(supplied)
        started = time.perf_counter()
        try:
            path = request.url.path
            client = request.client.host if request.client else "unknown"
            limited = False
            if manage_rate_limits and path not in {"/api/v1/health", "/api/v1/ready"}:
                now = time.monotonic()
                with rate_lock:
                    window, count = rate_windows.get(client, (now, 0))
                    if now - window >= 60:
                        window, count = now, 0
                    limited = count >= settings.rate_limit_per_minute
                    rate_windows[client] = (window, count + 1)
            protected = (
                request.method == "POST" and path == "/api/v1/observations"
            ) or (
                request.method == "GET"
                and path.startswith("/api/v1/locations/")
                and path.endswith("/analytics")
            )
            if limited:
                response = _error(
                    request, 429, "rate_limited", "Request rate limit exceeded"
                )
            elif protected:
                token = settings.operator_token
                if token is None:
                    code = (
                        "writes_disabled"
                        if request.method == "POST"
                        else "operator_disabled"
                    )
                    response = _error(request, 403, code, "Operator access disabled")
                else:
                    authorization = request.headers.get("authorization", "")
                    supplied = (
                        authorization[7:] if authorization.startswith("Bearer ") else ""
                    )
                    if not compare_digest(supplied, token):
                        response = _error(
                            request,
                            401,
                            "unauthorized",
                            "Operator authorization required",
                        )
                    else:
                        response = None
            else:
                response = None
            if response is None:
                length = request.headers.get("content-length")
                if length is not None and (
                    not length.isdigit() or int(length) > settings.max_body_bytes
                ):
                    response = _error(
                        request, 413, "body_too_large", "Request body too large"
                    )
                elif request.method in {"POST", "PUT", "PATCH"}:
                    body = bytearray()
                    async for chunk in request.stream():
                        body.extend(chunk)
                        if len(body) > settings.max_body_bytes:
                            break
                    if len(body) > settings.max_body_bytes:
                        response = _error(
                            request, 413, "body_too_large", "Request body too large"
                        )
                    else:
                        request._body = bytes(body)
                if response is None:
                    response = await call_next(request)
        except Exception:
            logger.error(json.dumps({"event": "request_unhandled"}))
            response = _error(request, 500, "internal_error", "Internal server error")
        response.headers["X-Request-ID"] = request.state.request_id
        route = request.scope.get("route")
        logger.info(
            json.dumps(
                {
                    "event": "request",
                    "request_id": request.state.request_id,
                    "method": request.method,
                    "route": getattr(route, "path", "unmatched"),
                    "status": response.status_code,
                    "duration_ms": round((time.perf_counter() - started) * 1000, 2),
                }
            ),
        )
        return response

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, _exc: RequestValidationError):
        return _error(request, 422, "validation_error", "Invalid request")

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException):
        message = {404: "Not found", 405: "Method not allowed"}.get(
            exc.status_code, "Request failed"
        )
        return _error(request, exc.status_code, "http_error", message)

    router = APIRouter(prefix="/api/v1")

    @router.get("/health", response_model=HealthResponse)
    async def health() -> HealthResponse:
        return HealthResponse()

    @router.get(
        "/ready", response_model=ReadinessResponse, responses={503: {"model": ApiError}}
    )
    async def ready(request: Request):
        database_available = _database_current(request.app)
        if not database_available and not request.app.state.database_available:
            # A database created after startup can become ready without a restart.
            if _database_signature(request.app.state.repository.path) is not None:
                await _refresh_database(request.app)
                database_available = _database_current(request.app)
        if not (request.app.state.model_available and database_available):
            return _error(
                request,
                503,
                "not_ready",
                "Required integrations unavailable",
                {
                    "model_available": request.app.state.model_available,
                    "database_available": database_available,
                },
            )
        return ReadinessResponse(
            status="ready", model_available=True, database_available=True
        )

    @router.post(
        "/predictions/current",
        response_model=PredictionResponse,
        responses={503: {"model": ApiError}},
    )
    def predict_current(request: Request, payload: PredictionRequest):
        service = request.app.state.prediction_service
        if service is None:
            return _error(
                request, 503, "model_unavailable", "Verified model unavailable"
            )
        try:
            result = service.predict([_state(payload)])[0]
        except UnsupportedArrivalState:
            return _error(
                request,
                422,
                "unsupported_state",
                "Zero operational counters are unsupported",
            )
        except ValueError:
            return _error(request, 503, "model_unavailable", "Model output unavailable")
        return _response(result, service)

    @router.post(
        "/predictions/current/batch",
        response_model=BatchPredictionResponse,
        responses={413: {"model": ApiError}, 503: {"model": ApiError}},
    )
    def predict_batch(request: Request, payload: BatchPredictionRequest):
        if len(payload.items) > request.app.state.settings.max_batch_size:
            return _error(request, 413, "batch_too_large", "Batch size limit exceeded")
        service = request.app.state.prediction_service
        if service is None:
            return _error(
                request, 503, "model_unavailable", "Verified model unavailable"
            )
        try:
            results = service.predict([_state(item) for item in payload.items])
        except UnsupportedArrivalState:
            return _error(
                request,
                422,
                "unsupported_state",
                "Zero operational counters are unsupported",
            )
        except ValueError:
            return _error(request, 503, "model_unavailable", "Model output unavailable")
        return BatchPredictionResponse(
            items=[_response(row, service) for row in results]
        )

    @router.get(
        "/models/metadata",
        response_model=ModelMetadataResponse,
        responses={503: {"model": ApiError}},
    )
    def model_metadata(request: Request):
        service = request.app.state.prediction_service
        if service is None:
            return _error(
                request, 503, "model_unavailable", "Verified model unavailable"
            )
        return ModelMetadataResponse(
            model_available=True,
            feature_version=service.feature_version,
            feature_sha256=feature_identity(),
            models=[
                ModelIdentity(
                    model_id=POINT_ID,
                    artifact_sha256=service.identities["xgboost"],
                    role="restricted_point",
                ),
                ModelIdentity(
                    model_id=INTERVAL_ID,
                    artifact_sha256=service.identities["interval_point_and_bounds"],
                    role="interval_point_and_bounds",
                ),
                ModelIdentity(
                    model_id=SURVIVAL_ID,
                    artifact_sha256=service.identities["coherent"],
                    role="service_probabilities",
                ),
            ],
            limitations=LIMITATIONS,
        )

    app.include_router(router)
    app.include_router(operational_router)
    return app


app = create_app()
