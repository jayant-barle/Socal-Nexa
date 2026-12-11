# Testing & Verification — Stage 05 (v0.5.0)

## Stage 05 Test Cases (`tests/test_facebook_auth.py`)

- `test_auth_detection_states_and_account_parsing`
- `test_login_workflow_navigation_disconnect_and_startup_failure`
- `test_page_discovery_zero_one_multiple_and_manual_validation`
- `test_account_service_persistence_and_safe_disconnect`
- `test_worker_duplicate_prevention_and_ui_states`

## Manual Verification Instructions (Optional Real Chrome)

1. Launch `.\.venv\Scripts\python.exe -m app.main` and open **Facebook Account**.
2. Click **Connect Facebook** and sign in manually inside the opened Chrome window (complete any 2FA/checkpoint directly in Chrome).
3. Verify detected account name and accessible Pages (or validate a Page URL manually), then click **Confirm Selected Page**.
4. Click **Disconnect** to verify status returns to **Not Connected** while preserving `data/browser_profile/`.

## Verification Results (v0.5.0)

- `pytest -v`: **33 passed**
- `pytest --cov=app --cov-report=term-missing`: **33 passed**
- `ruff check .` & `ruff format --check .`: **All checks passed**
- Application launch and shutdown verified (`EXIT_CODE: 0`).

---

# Testing & Verification — Stage 04 (v0.4.0)

## Stage 04 Test Cases (`tests/test_browser.py`)

- `test_browser_config_validation`
- `test_chrome_detection_paths_registry_and_missing`
- `test_browser_lifecycle_duplicate_launch_and_graceful_shutdown`
- `test_startup_failure_and_profile_locking`
- `test_unexpected_termination_updates_state_and_health`
- `test_application_shutdown_stops_active_browser`

## Verification Results (v0.4.0)

- `pytest -v`: **28 passed**
- `pytest --cov=app --cov-report=term-missing`: **28 passed**, **92%** total coverage across `app/`
- `ruff check .` & `ruff format --check .`: **All checks passed**
- Application launch and shutdown verified (`EXIT_CODE: 0`).

---

# Testing & Verification — Stage 03 Remediation (v0.3.1)

## Additional Stage 03 Remediation Test Cases

- `tests/test_database.py`:
  - Updated `test_database_initialization_and_migrations` to verify migrations `0001` and `0002`, `publishing_history` table creation, and `PRAGMA integrity_check` (`ok`).
- `tests/test_repositories.py`:
  - `test_publishing_history_creation_retrieval_nullable_and_invalid_refs`

## Verification Results (v0.3.1)

- `pytest -v`: **22 passed**
- `pytest --cov=app --cov-report=term-missing`: **22 passed**
- `ruff check .` & `ruff format --check .`: **All checks passed**
- Application launch and shutdown verified (`EXIT_CODE: 0`), `PRAGMA integrity_check` returned `ok`.

---

# Testing & Verification — Stage 03 (v0.3.0)

## Stage 03 Test Cases

- `tests/test_database.py`:
  - `test_database_initialization_and_migrations`
  - `test_transaction_rollback_on_error`
  - `test_foreign_key_constraint_enforced`
- `tests/test_repositories.py`:
  - `test_settings_repository_types_and_secret_rejection`
  - `test_config_manager_syncs_with_settings_repository`
  - `test_domain_repositories_crud_and_constraints`

## Verification Results (Stage 03)

- `pytest -v`: **21 passed**
- `pytest --cov=app --cov-report=term-missing`: **21 passed**, coverage reported in CI/verification run
- `ruff check .` & `ruff format --check .`: **All checks passed**
- Application launch and shutdown verified (`EXIT_CODE: 0`, `data/social_nexa.db` initialized cleanly).

---

# Testing & Verification — Stage 02 (v0.2.0)

## Test Environment

- **OS:** Windows 11 (`Win32NT 10.0.26300.0`)
- **Python:** 3.14.7
- **Dependencies:** `PySide6==6.12.1`, `pytest==9.2.0`, `pytest-cov==7.1.0`, `ruff==0.17.7`

## Test Commands

```powershell
python -m pytest -v
python -m pytest --cov=app --cov-report=term-missing
ruff check .
ruff format --check .
```

## Stage 02 Test Cases

- `tests/test_application.py`:
  - `test_application_metadata_and_window_initialization`
- `tests/test_navigation.py`:
  - `test_sidebar_and_all_ten_screens_registered`
  - `test_navigation_across_all_screens_updates_state_and_header`
  - `test_sidebar_click_triggers_navigation`
  - `test_invalid_navigation_is_handled_safely`

## Verification Results (Stage 02)

- `pytest -v`: **15 passed**
- `pytest --cov=app --cov-report=term-missing`: **15 passed**, 95% total coverage across `app/`
- `ruff check .`: **All checks passed**
- `ruff format --check .`: **All files formatted**
- Application launch and shutdown verified (`EXIT_CODE: 0`).

---

# Testing & Verification — Stage 01 (v0.1.0)

## Test Environment

- **OS:** Windows 11 (`Win32NT 10.0.26300.0`)
- **Python:** 3.14.7
- **Dependencies:** `PySide6==6.12.1`, `pytest==9.2.0`, `pytest-cov==7.1.0`, `ruff==0.17.7`

## Test Commands

```powershell
python --version
python -m pip --version
python -m pytest -v
python -m pytest --cov=app --cov-report=term-missing
ruff check .
ruff format --check .
```

## Test Cases

- `tests/test_paths.py`:
  - `test_get_app_root_ignores_cwd`
  - `test_resolve_paths_from_custom_root`
  - `test_ensure_directories_creates_all_dirs`
- `tests/test_config.py`:
  - `test_default_configuration_loading`
  - `test_configuration_update_and_persistence`
  - `test_configuration_validation_rejects_invalid_updates`
  - `test_invalid_config_file_falls_back_to_defaults`
  - `test_partial_invalid_values_and_secret_keys_are_ignored_on_load`
- `tests/test_logging.py`:
  - `test_logging_initialization_and_file_creation`
  - `test_logging_redacts_secrets_and_logs_exceptions`
- `tests/test_application.py`:
  - `test_application_metadata_and_window_initialization`

## Verification Results

- `pytest -v`: **11 passed**
- `pytest --cov=app --cov-report=term-missing`: **11 passed**, 87% total coverage across `app/`
- `ruff check .`: **All checks passed**
- `ruff format --check .`: **16 files already formatted**
- Clean virtual environment install and application launch/shutdown verified.
