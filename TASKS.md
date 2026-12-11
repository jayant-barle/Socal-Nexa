# Tasks — Stage 01 (v0.1.0)

- [x] Inspect workspace, Python version, Windows compatibility, Git, and installed packages
- [x] Create modular directory structure (`app/`, `tests/`, `data/`, `logs/`, `media/`, `config/`, `backups/`, `docs/`)
- [x] Set up isolated `.venv` with `PySide6`, `pytest`, `pytest-cov`, and `ruff`
- [x] Configure `pyproject.toml`, `requirements.txt`, `.gitignore`, `.env.example`, and `.python-version`
- [x] Implement centralized path resolution (`app/utils/paths.py`)
- [x] Implement configuration defaults and manager (`app/config/defaults.py`, `app/core/config_manager.py`)
- [x] Implement rotating file and console logging with secret redaction (`app/logging/logger.py`)
- [x] Implement minimal PySide6 entry point and application controller (`app/main.py`, `app/core/application.py`)
- [x] Write automated tests for paths, config, logging, and application metadata
- [x] Verify `pytest`, `pytest-cov`, `ruff check`, `ruff format --check`, clean install, and app launch/shutdown
- [x] Create Stage 01 documentation (`README.md`, `PRD.md`, `ARCHITECTURE.md`, `IMPLEMENTATION_PLAN.md`, `TASKS.md`, `TESTING.md`, `CHANGELOG.md`, `SECURITY.md`, `CONFIGURATION.md`)
- [x] Initialize Git repository and commit Stage 01 foundation
