"""Default configuration values and validation constants."""

from typing import Any

from app import __app_name__, __version__
from app.utils.paths import AppPaths, resolve_paths

VALID_LOG_LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
VALID_THEMES = ("system", "light", "dark")
SECRET_KEY_MARKERS = (
    "token",
    "password",
    "secret",
    "api_key",
    "apikey",
    "credential",
    "private_key",
)


def get_default_config(paths: AppPaths | None = None) -> dict[str, Any]:
    """Return a fresh copy of the default application configuration."""
    resolved = paths if paths is not None else resolve_paths()
    return {
        "app_name": __app_name__,
        "app_version": __version__,
        "logging_level": "INFO",
        "theme": "system",
        "media_dir": str(resolved.media_dir),
        "database_dir": str(resolved.data_dir),
        "automation_enabled": False,
    }
