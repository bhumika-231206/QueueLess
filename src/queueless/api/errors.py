"""Shared safe API error envelope."""

from fastapi import Request
from fastapi.responses import JSONResponse

from queueless.api.contracts import ApiError


def error_response(
    request: Request,
    status: int,
    code: str,
    message: str,
    details: dict[str, bool] | None = None,
) -> JSONResponse:
    body = ApiError(
        code=code,
        message=message,
        request_id=request.state.request_id,
        details=details,
    )
    return JSONResponse(status_code=status, content=body.model_dump(exclude_none=True))
