# Architecture — Social Nexa (Stage 05 — v0.5.0)

## 1. Current Architecture

Stage 05 adds the Facebook authentication and Page selection layer (`app/integrations/facebook/`), a single-thread Playwright Qt worker (`FacebookBrowserWorker`), and interactive `FacebookAccountPage` integration:

```text
app/main.py
   └── app/core/application.py (SocialNexaApplication)
          ├── app/ui/main_window.py (MainWindow, QStackedWidget)
          │      ├── app/ui/theme/ (colors, typography, styles)
          │      ├── app/ui/components/ (Sidebar, Header, StatCard, ContentCard, EmptyState, ...)
          │      └── app/ui/pages/ (10 screens; FacebookAccountPage wired to FacebookAccountService + Worker)
          ├── app/integrations/facebook/ (FacebookAuthWorkflow, auth_detector, page_discovery, FacebookAccountService, FacebookBrowserWorker)
          ├── app/browser/ (BrowserManager, BrowserConfig, detect_chrome_executable, BrowserSession, BrowserHealthStatus)
          ├── app/core/config_manager.py (ConfigManager + optional SettingsRepository sync)
          │      └── app/config/defaults.py
          ├── app/database/ (DatabaseConnection, DatabaseManager, migrations 0001-0003, models, repositories)
          ├── app/logging/logger.py (setup_logging, get_logger, RedactingFilter)
          └── app/utils/paths.py (AppPaths, resolve_paths, ensure_directories)
```

## 2. Module Responsibilities

- `app/main.py`: Entry point that initializes `QApplication` and delegates lifecycle execution to `SocialNexaApplication`.
- `app/core/application.py`: Coordinates startup, Qt metadata (`applicationName`, `applicationVersion`), temporary `MainWindow`, and clean shutdown.
- `app/core/config_manager.py`: Loads, validates, merges, and persists local JSON configuration (`config/settings.json`) while rejecting secret-like keys.
- `app/config/defaults.py`: Defines default settings and validation constants (`VALID_LOG_LEVELS`, `VALID_THEMES`, `SECRET_KEY_MARKERS`).
- `app/logging/logger.py`: Configures console and `RotatingFileHandler` logging (`logs/social_nexa.log`) with credential redaction.
- `app/utils/paths.py`: Resolves `root_dir`, `data_dir`, `logs_dir`, `media_dir`, `config_dir`, and `backups_dir` relative to the package root rather than the current working directory.

## 3. Dependency Boundaries

- `app/utils/paths.py` has no internal dependencies.
- `app/config/defaults.py` depends only on `app` metadata and `app/utils/paths.py`.
- `app/logging/logger.py` depends only on the Python standard library.
- `app/core/` coordinates configuration, logging, paths, and Qt UI.
- No AI, browser, database, or network automation packages are included in Stage 01.

## 4. Future Extension Points

- `app/core/application.py` can host navigation, service registration, and background workers in later stages.
- `app/core/config_manager.py` preserves unknown valid keys so new stage settings integrate cleanly without breaking existing user configs.
- `app/utils/paths.py` already provisions `data/`, `media/`, and `backups/` for upcoming storage and media modules.
