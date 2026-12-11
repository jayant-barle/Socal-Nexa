"""Centralized rotating file and console logging with secret redaction."""

import logging
import re
from logging.handlers import RotatingFileHandler
from pathlib import Path

BASE_LOGGER_NAME = "social_nexa"
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
MAX_LOG_BYTES = 5 * 1024 * 1024
BACKUP_COUNT = 5

_SECRET_PATTERN = re.compile(
    r"(?i)\b(token|password|passwd|secret|api_key|apikey|authorization|bearer)\b"
    r"(\s*[:=]\s*|\s+)([^\s,;\"']+)"
)


class RedactingFilter(logging.Filter):
    """Mask common credential and token patterns before log emission."""

    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()
        redacted = _SECRET_PATTERN.sub(r"\1\2[REDACTED]", message)
        if redacted != message:
            record.msg = redacted
            record.args = ()
        return True


def _normalize_level(level: str) -> int:
    if isinstance(level, str):
        candidate = logging.getLevelName(level.upper())
        if isinstance(candidate, int):
            return candidate
    return logging.INFO


def setup_logging(
    logs_dir: Path,
    level: str = "INFO",
    logger_name: str = BASE_LOGGER_NAME,
) -> logging.Logger:
    """Configure console and rotating file logging for the application."""
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_file = logs_dir / "social_nexa.log"

    logger = logging.getLogger(logger_name)
    logger.setLevel(_normalize_level(level))
    logger.propagate = False

    # Replace existing handlers so repeated initialization never duplicates log lines.
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()

    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=DATE_FORMAT)
    redactor = RedactingFilter()

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.addFilter(redactor)

    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=MAX_LOG_BYTES,
        backupCount=BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    file_handler.addFilter(redactor)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger


def get_logger(name: str | None = None) -> logging.Logger:
    """Return the base application logger or a named child logger."""
    if not name or name == BASE_LOGGER_NAME:
        return logging.getLogger(BASE_LOGGER_NAME)
    if name.startswith(f"{BASE_LOGGER_NAME}."):
        return logging.getLogger(name)
    return logging.getLogger(f"{BASE_LOGGER_NAME}.{name}")


def shutdown_logging(logger_name: str = BASE_LOGGER_NAME) -> None:
    """Flush and close all handlers attached to the application logger."""
    logger = logging.getLogger(logger_name)
    for handler in list(logger.handlers):
        handler.flush()
        handler.close()
        logger.removeHandler(handler)
