# Changelog

All notable changes to Social Nexa will be documented in this file.

## [0.1.0] - 2026-12-11 (Stage 01)

### Added
- Initial project structure (`app/`, `tests/`, `data/`, `logs/`, `media/`, `config/`, `backups/`, `docs/`).
- Python packaging and tooling configuration (`pyproject.toml`, `requirements.txt`, `.python-version`, `.gitignore`, `.env.example`).
- Centralized path utility (`app/utils/paths.py`) independent of current working directory.
- Configuration defaults and JSON manager (`app/config/defaults.py`, `app/core/config_manager.py`) with validation and secret-key protection.
- Rotating file and console logging (`app/logging/logger.py`) with credential redaction.
- Minimal PySide6 foundation window and application lifecycle controller (`app/main.py`, `app/core/application.py`).
- Unit tests (`tests/test_paths.py`, `tests/test_config.py`, `tests/test_logging.py`, `tests/test_application.py`).
- Foundational documentation (`README.md`, `PRD.md`, `ARCHITECTURE.md`, `IMPLEMENTATION_PLAN.md`, `TASKS.md`, `TESTING.md`, `SECURITY.md`, `CONFIGURATION.md`).
