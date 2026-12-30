"""Structured logging configuration powered by structlog and TimedRotatingFileHandler."""

from datetime import datetime, timezone
import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path
import structlog
from server.src.config import config
from server.src.constants import SENSITIVE_FIELDS

IS_DEVELOPMENT = config.is_development
IS_TEST = config.node_env == "test"
LOG_LEVEL = logging.CRITICAL + 10 if IS_TEST else (logging.DEBUG if IS_DEVELOPMENT else logging.INFO)

LOG_DIRECTORY = Path(config.log_directory).resolve()
LOG_DIRECTORY.mkdir(parents=True, exist_ok=True)

_SENSITIVE_KEY_SET = frozenset(
    pattern.split(".")[-1].lower() for pattern in SENSITIVE_FIELDS
)


def _scrub_sensitive(value):
    """Recursively remove keys matching ``SENSITIVE_FIELDS`` (mirrors Pino ``remove: true``)."""
    if isinstance(value, dict):
        return {
            k: _scrub_sensitive(v)
            for k, v in value.items()
            if str(k).lower() not in _SENSITIVE_KEY_SET
        }
    if isinstance(value, list):
        return [_scrub_sensitive(item) for item in value]
    return value


def _redact_processor(_logger, _method_name, event_dict):
    """Structlog processor that strips sensitive keys before serialization."""
    return _scrub_sensitive(event_dict)


def _pino_schema_processor(_logger, method_name, event_dict):
    """Align JSON keys with Pino (`time`, `level_label`, `service`, `environment`, `msg`)."""
    event_dict["time"] = datetime.now(timezone.utc).isoformat()
    event_dict["level_label"] = method_name.lower()
    event_dict["service"] = config.service
    event_dict["environment"] = config.node_env
    if "event" in event_dict:
        event_dict["msg"] = event_dict.pop("event")
    return event_dict


def _build_rotating_handler(
    file_location: str,
    min_level: int = logging.INFO,
    retention_count: int = 180,
) -> TimedRotatingFileHandler:
    """Create a daily rotating JSON file handler matching ``pino-roll``."""
    target_path = LOG_DIRECTORY / f"{file_location}.json"
    target_path.parent.mkdir(parents=True, exist_ok=True)

    handler = TimedRotatingFileHandler(
        filename=str(target_path),
        when="midnight",
        interval=1,
        backupCount=retention_count,
        encoding="utf-8",
        utc=True,
    )
    handler.setLevel(min_level)
    handler.setFormatter(logging.Formatter("%(message)s"))
    return handler


def _build_console_handler() -> logging.StreamHandler:
    """Create a colorized terminal handler matching ``pino-pretty`` in development."""
    handler = logging.StreamHandler()
    handler.setLevel(LOG_LEVEL)
    handler.setFormatter(logging.Formatter("%(message)s"))
    return handler


def _configure_structlog() -> None:
    processors = [
        structlog.stdlib.filter_by_level,
        _redact_processor,
        _pino_schema_processor,
    ]
    if IS_DEVELOPMENT:
        processors.append(structlog.dev.ConsoleRenderer(colors=True))
    else:
        processors.append(structlog.processors.JSONRenderer())

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=False,
    )


def _create_logger(name: str, handlers: list[logging.Handler]) -> structlog.stdlib.BoundLogger:
    stdlib_logger = logging.getLogger(f"hometeacher.{name}")
    stdlib_logger.handlers.clear()
    stdlib_logger.propagate = False
    stdlib_logger.setLevel(LOG_LEVEL)

    if not IS_TEST:
        for handler in handlers:
            stdlib_logger.addHandler(handler)
        if IS_DEVELOPMENT:
            stdlib_logger.addHandler(_build_console_handler())

    return structlog.wrap_logger(stdlib_logger)


_configure_structlog()

system_logger = _create_logger(
    "system",
    [
        _build_rotating_handler("system/app-info", min_level=logging.INFO, retention_count=180),
        _build_rotating_handler("system/app-error", min_level=logging.ERROR, retention_count=180),
    ],
)

audit_logger = _create_logger(
    "audit",
    [
        _build_rotating_handler("audit/app-audit", min_level=logging.INFO, retention_count=180),
    ],
)

access_logger = _create_logger(
    "access",
    [
        _build_rotating_handler("access/app-access", min_level=logging.INFO, retention_count=180),
    ],
)

loggers = {
    "system_logger": system_logger,
    "audit_logger": audit_logger,
    "access_logger": access_logger,
}
