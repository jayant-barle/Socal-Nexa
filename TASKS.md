# Tasks — Stage 05 (v0.5.0)

- [x] Audit Stage 04 baseline (`3f1f65f`), `facebook_accounts` schema, `AccountRepository`, and `FacebookAccountPage`
- [x] Add sequential migration `0003_facebook_account_metadata.py` and extend `FacebookAccount` / `AccountRepository`
- [x] Implement `app/integrations/facebook/` (`exceptions.py`, `auth_detector.py`, `page_discovery.py`, `facebook_auth.py`, `account_service.py`, `worker.py`)
- [x] Wire `FacebookAccountPage`, `MainWindow`, and `SocialNexaApplication` with single-thread Playwright worker
- [x] Write mocked tests (`tests/test_facebook_auth.py`) and update `tests/test_database.py`
- [x] Update documentation, bump version to `0.5.0`, run full verification suite, and commit

---

# Tasks — Stage 04 (v0.4.0)

- [x] Audit Stage 03 baseline (`7c7f773`) and evaluate Playwright vs Selenium
- [x] Add `playwright>=1.49,<2.0` to `pyproject.toml` and `requirements.txt`
- [x] Implement `app/browser/` (`exceptions.py`, `browser_config.py`, `browser_detector.py`, `browser_health.py`, `browser_session.py`, `browser_manager.py`)
- [x] Integrate `BrowserManager` into `SocialNexaApplication` startup/shutdown without auto-launching Chrome
- [x] Write mocked browser tests (`tests/test_browser.py`) covering detection, config, lifecycle, locking, health, and shutdown
- [x] Create `BROWSER_AUTOMATION.md` and update documentation and version (`0.4.0`)
- [x] Run full verification suite (`pytest`, `pytest-cov`, `ruff`, app launch/shutdown) and commit

---

# Tasks — Stage 03 Remediation (v0.3.1)

- [x] Inspect Git state, commit `64022d6`, migrations, models, repositories, and tests
- [x] Add sequential migration `0002_publishing_history.py` without modifying `0001_initial_schema.py`
- [x] Add `PublishingHistoryRecord` model and `PublishingRepository` history methods
- [x] Create root-level `DATABASE_SCHEMA.md`
- [x] Add tests for `0002` migration, `publishing_history` constraints, nullable fields, invalid references, and `PRAGMA integrity_check`
- [x] Bump version to `0.3.1`, update docs, verify full suite, and commit

---

# Tasks — Stage 03 (v0.3.0)

- [x] Audit Stage 02 codebase, `ConfigManager`, logging, UI screens, tests, and Git state
- [x] Implement SQLite connection, transaction manager, and custom database exceptions (`app/database/connection.py`, `exceptions.py`)
- [x] Implement schema migration runner and initial schema (`app/database/manager.py`, `migrations/0001_initial_schema.py`)
- [x] Create typed dataclass models (`app/database/models/`)
- [x] Create parameterized repositories (`app/database/repositories/`)
- [x] Extend `ConfigManager` to synchronize with `SettingsRepository` and integrate `DatabaseManager` into `SocialNexaApplication`
- [x] Write automated tests for migrations, transactions, foreign keys, and all repositories
- [x] Verify `pytest`, `pytest-cov`, `ruff check`, `ruff format --check`, and app launch/shutdown
- [x] Update documentation and commit Stage 03 changes

---

# Tasks — Stage 02 (v0.2.0)

- [x] Audit Stage 01 codebase, structure, config, logging, tests, and Git status
- [x] Create centralized dark neon-lime theme system (`app/ui/theme/`)
- [x] Create reusable UI components (`app/ui/components/`)
- [x] Implement all ten placeholder screens and `ActivityLogsPage` (`app/ui/pages/`)
- [x] Implement persistent `MainWindow` with `QStackedWidget` navigation (`app/ui/main_window.py`)
- [x] Update version to `0.2.0` and integrate `MainWindow` in `app/core/application.py`
- [x] Add automated tests for window initialization, sidebar, all 10 screens, and navigation (`tests/test_navigation.py`)
- [x] Verify `pytest`, `pytest-cov`, `ruff check`, `ruff format --check`, and app launch/shutdown
- [x] Update documentation and commit Stage 02 changes

---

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
