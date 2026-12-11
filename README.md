# Social Nexa

AI-powered social media automation desktop application built with Python and PySide6 for Windows 11.

> **Current Status:** Stage 05 of 22 (`v0.5.0`) — Facebook Authentication & Page Selection (interactive Chrome login, positive session verification, Page discovery/manual URL fallback, and SQLite Page metadata persistence). Publishing, AI, and trend features are not yet implemented.

## Prerequisites

- Windows 11 (64-bit)
- Python 3.11 or newer (verified on Python 3.14.7)
- Git

## Environment Setup & Installation (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

For runtime-only installation:

```powershell
pip install -r requirements.txt
```

## Application Startup

```powershell
.\.venv\Scripts\python.exe -m app.main
```

## Testing & Quality Checks

```powershell
python -m pytest -v
python -m pytest --cov=app --cov-report=term-missing
ruff check .
ruff format --check .
```

## Project Structure

```text
SocialNexa/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config/
│   │   ├── __init__.py
│   │   └── defaults.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── application.py
│   │   └── config_manager.py
│   ├── logging/
│   │   ├── __init__.py
│   │   └── logger.py
│   └── utils/
│       ├── __init__.py
│       └── paths.py
├── tests/
│   ├── __init__.py
│   ├── test_application.py
│   ├── test_config.py
│   ├── test_logging.py
│   └── test_paths.py
├── backups/
├── config/
├── data/
├── docs/
├── logs/
├── media/
├── pyproject.toml
├── requirements.txt
└── README.md
```
