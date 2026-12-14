"""Small, typed environment configuration for the Phase 4A API."""

import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

DEFAULT_DB = Path("data/operational/queueless.sqlite3")


@dataclass(frozen=True, slots=True)
class Settings:
    cors_origins: tuple[str, ...] = ()
    max_batch_size: int = 100
    log_level: str = "INFO"
    load_models: bool = True
    database_path: Path = DEFAULT_DB
    freshness_seconds: int = 300
    operator_token: str | None = field(default=None, repr=False)
    max_body_bytes: int = 1_048_576
    rate_limit_per_minute: int = 600
    openapi_enabled: bool = True

    def __post_init__(self) -> None:
        if not isinstance(self.load_models, bool):
            raise ValueError("load_models must be boolean")
        if (
            not isinstance(self.database_path, Path)
            or str(self.database_path) == ":memory:"
        ):
            raise ValueError("database_path must be a filesystem path")
        if (
            isinstance(self.freshness_seconds, bool)
            or not 1 <= self.freshness_seconds <= 86400
        ):
            raise ValueError("freshness_seconds must be between 1 and 86400")
        if self.operator_token is not None and (
            not isinstance(self.operator_token, str)
            or len(self.operator_token) < 32
            or self.operator_token != self.operator_token.strip()
        ):
            raise ValueError("operator token must have at least 32 characters")
        if (
            isinstance(self.max_batch_size, bool)
            or not 1 <= self.max_batch_size <= 1000
        ):
            raise ValueError("max_batch_size must be between 1 and 1000")
        if self.log_level not in {"DEBUG", "INFO", "WARNING", "ERROR"}:
            raise ValueError("unsupported log level")
        if (
            type(self.max_body_bytes) is not int
            or not 1024 <= self.max_body_bytes <= 10_485_760
        ):
            raise ValueError("max_body_bytes must be between 1024 and 10485760")
        if (
            type(self.rate_limit_per_minute) is not int
            or not 1 <= self.rate_limit_per_minute <= 100000
        ):
            raise ValueError("rate_limit_per_minute must be between 1 and 100000")
        if type(self.openapi_enabled) is not bool:
            raise ValueError("openapi_enabled must be boolean")
        if len(set(self.cors_origins)) != len(self.cors_origins):
            raise ValueError("duplicate CORS origin")
        for origin in self.cors_origins:
            parts = urlsplit(origin)
            if (
                parts.scheme not in {"http", "https"}
                or not parts.netloc
                or parts.path
                or parts.query
                or parts.fragment
                or "*" in origin
                or parts.username
                or parts.password
            ):
                raise ValueError("CORS origins must be explicit HTTP(S) origins")

    @classmethod
    def from_env(cls) -> "Settings":
        raw_size = os.getenv("QUEUELESS_API_MAX_BATCH_SIZE", "100")
        try:
            size = int(raw_size)
        except ValueError as exc:
            raise ValueError("invalid QUEUELESS_API_MAX_BATCH_SIZE") from exc
        origins = tuple(
            value.strip()
            for value in os.getenv("QUEUELESS_API_CORS_ORIGINS", "").split(",")
            if value.strip()
        )
        raw_load = os.getenv("QUEUELESS_API_LOAD_MODELS", "true").lower()
        if raw_load not in {"true", "false"}:
            raise ValueError("QUEUELESS_API_LOAD_MODELS must be true or false")
        raw_freshness = os.getenv("QUEUELESS_API_FRESHNESS_SECONDS", "300")
        try:
            freshness = int(raw_freshness)
        except ValueError as exc:
            raise ValueError("invalid QUEUELESS_API_FRESHNESS_SECONDS") from exc
        raw_db = os.getenv("QUEUELESS_API_DB_PATH")
        if raw_db is not None and not raw_db.strip():
            raise ValueError("QUEUELESS_API_DB_PATH cannot be empty")
        raw_openapi = os.getenv("QUEUELESS_API_OPENAPI_ENABLED", "true").lower()
        if raw_openapi not in {"true", "false"}:
            raise ValueError("QUEUELESS_API_OPENAPI_ENABLED must be true or false")
        return cls(
            cors_origins=origins,
            max_batch_size=size,
            log_level=os.getenv("QUEUELESS_API_LOG_LEVEL", "INFO").upper(),
            load_models=raw_load == "true",
            database_path=Path(raw_db) if raw_db is not None else DEFAULT_DB,
            freshness_seconds=freshness,
            operator_token=os.getenv("QUEUELESS_API_OPERATOR_TOKEN") or None,
            max_body_bytes=int(os.getenv("QUEUELESS_API_MAX_BODY_BYTES", "1048576")),
            rate_limit_per_minute=int(
                os.getenv("QUEUELESS_API_RATE_LIMIT_PER_MINUTE", "600")
            ),
            openapi_enabled=raw_openapi == "true",
        )
