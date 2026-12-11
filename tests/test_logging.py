"""Tests for centralized logging, file creation, and secret redaction."""

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from app.logging.logger import get_logger, setup_logging, shutdown_logging


def test_logging_initialization_and_file_creation(tmp_path: Path) -> None:
    logs_dir = tmp_path / "logs"
    logger = setup_logging(logs_dir, level="DEBUG", logger_name="test_logger_init")
    try:
        assert logger.level == logging.DEBUG
        assert any(isinstance(h, RotatingFileHandler) for h in logger.handlers)

        logger.info("Application started")
        log_file = logs_dir / "social_nexa.log"
        assert log_file.exists()
        content = log_file.read_text(encoding="utf-8")
        assert "INFO" in content
        assert "Application started" in content
    finally:
        shutdown_logging("test_logger_init")


def test_logging_redacts_secrets_and_logs_exceptions(tmp_path: Path) -> None:
    logs_dir = tmp_path / "logs"
    setup_logging(logs_dir, level="INFO", logger_name="social_nexa")
    try:
        child = get_logger("security_test")
        child.info("Connecting with token=supersecret123 and api_key: mykey456")

        try:
            raise RuntimeError("boom")
        except RuntimeError:
            child.exception("Unhandled failure")

        log_file = logs_dir / "social_nexa.log"
        content = log_file.read_text(encoding="utf-8")
        assert "supersecret123" not in content
        assert "mykey456" not in content
        assert "[REDACTED]" in content
        assert "RuntimeError: boom" in content
    finally:
        shutdown_logging("social_nexa")
