# Changelog

All notable changes to Social Nexa will be documented in this file.

## [0.5.0] - 2026-12-11 (Stage 05)

### Added
- Facebook authentication and Page selection integration (`app/integrations/facebook/`): interactive login workflow, positive UI-based auth/checkpoint/expiry detection, accessible Page discovery, manual Page URL validation fallback, and `FacebookAccountService`.
- Single-thread Playwright Qt worker (`FacebookBrowserWorker`) wired to `FacebookAccountPage` and `SocialNexaApplication` lifecycle.
- Sequential migration `0003_facebook_account_metadata.py` extending `facebook_accounts` with `account_id`, `account_display_name`, `page_url`, `browser_profile_ref`, and `last_verified_at`.
- Mocked test suite (`tests/test_facebook_auth.py`).

## [0.4.0] - 2026-12-11 (Stage 04)

### Added
- Playwright-based Chrome automation foundation (`app/browser/`) with Windows Chrome detection (`PROGRAMFILES`, `LOCALAPPDATA`, Windows Registry, `PATH`), `BrowserConfig` validation, `BrowserManager` lifecycle (`STOPPED -> STARTING -> RUNNING -> STOPPING -> STOPPED`, `ERROR`), `ProfileLock`, `BrowserSession`, and `BrowserHealthStatus`.
- Application lifecycle integration in `SocialNexaApplication` (`request_browser_start`, `browser_health`, and safe `shutdown()` cleanup without auto-launching Chrome on startup).
- Mocked unit test suite (`tests/test_browser.py`) and `BROWSER_AUTOMATION.md`.

## [0.3.1] - 2026-12-11 (Stage 03 Remediation)

### Added
- Sequential migration `0002_publishing_history.py` creating the `publishing_history` table and indexes.
- `PublishingHistoryRecord` dataclass model and `PublishingRepository.record_history`, `get_history_entry`, and `list_history` methods.
- Root-level `DATABASE_SCHEMA.md` documenting all tables, columns, foreign keys, indexes, migrations, and integrity/security rules.
- Automated tests for `publishing_history` migration, foreign keys, nullable fields, invalid references, and `PRAGMA integrity_check`.

## [0.3.0] - 2026-12-11 (Stage 03)

### Added
- SQLite connection and transaction manager (`app/database/connection.py`, `exceptions.py`) with `PRAGMA foreign_keys = ON` and WAL mode.
- Schema migration manager and initial schema (`app/database/manager.py`, `migrations/0001_initial_schema.py`) covering `settings`, `facebook_accounts`, `trend_topics`, `media_files`, `content_posts`, `publishing_queue`, `schedules`, `ai_providers`, and `activity_logs`.
- Typed dataclass models (`app/database/models/`) and parameterized repositories (`app/database/repositories/`).
- Unified `ConfigManager` synchronization with `SettingsRepository` and `DatabaseManager` lifecycle integration in `SocialNexaApplication`.
- Automated database and repository tests (`tests/test_database.py`, `tests/test_repositories.py`).

## [0.2.0] - 2026-12-11 (Stage 02)

### Added
- Centralized dark neon-lime design system (`app/ui/theme/colors.py`, `typography.py`, `styles.py`).
- Reusable UI components (`app/ui/components/`: `Sidebar`, `SidebarNavItem`, `Header`, `StatCard`, `StatusIndicator`, `ContentCard`, `SectionHeading`, `ToggleSettingRow`, `EmptyState`, `ActionButton`).
- Persistent desktop shell (`app/ui/main_window.py`) with `QStackedWidget` navigation and `ActivityLogsPage` wired to `logs/social_nexa.log`.
- Ten screen shells (`Dashboard`, `Trend Discovery`, `Content Studio`, `Folder Automation`, `Publishing Queue`, `Scheduler`, `Facebook Account`, `AI Configuration`, `Automation Settings`, `Activity Logs`).
- Automated navigation and window initialization tests (`tests/test_navigation.py`, `tests/test_application.py`).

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
