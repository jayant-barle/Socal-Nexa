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
