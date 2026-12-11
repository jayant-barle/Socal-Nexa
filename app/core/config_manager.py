"""Application configuration loading, validation, and safe persistence."""

import json
from pathlib import Path
from typing import TYPE_CHECKING, Any

from app.config.defaults import (
    SECRET_KEY_MARKERS,
    VALID_LOG_LEVELS,
    VALID_THEMES,
    get_default_config,
)
from app.logging.logger import get_logger
from app.utils.paths import AppPaths, resolve_paths

if TYPE_CHECKING:
    from app.database.repositories.settings_repository import SettingsRepository

logger = get_logger("config")


def _is_secret_key(key: str) -> bool:
    lowered = key.lower()
    return any(marker in lowered for marker in SECRET_KEY_MARKERS)


def _validate_value(key: str, value: Any) -> tuple[bool, Any]:
    """Validate a single setting value. Returns (is_valid, normalized_value)."""
    if key in ("app_name", "app_version", "media_dir", "database_dir"):
        if isinstance(value, str) and value.strip():
            return True, value.strip()
        return False, value

    if key == "logging_level":
        if isinstance(value, str) and value.upper() in VALID_LOG_LEVELS:
            return True, value.upper()
        return False, value

    if key == "theme":
        if isinstance(value, str) and value.lower() in VALID_THEMES:
            return True, value.lower()
        return False, value

    if key == "automation_enabled":
        if isinstance(value, bool):
            return True, value
        return False, value

    return True, value


class ConfigManager:
    """Manages local JSON configuration with defaults, validation, and secret protection."""

    def __init__(
        self,
        config_path: Path | None = None,
        paths: AppPaths | None = None,
        settings_repo: "SettingsRepository | None" = None,
    ) -> None:
        self.paths = paths if paths is not None else resolve_paths()
        self.config_path = (
            Path(config_path)
            if config_path is not None
            else self.paths.config_dir / "settings.json"
        )
        self._settings_repo = settings_repo
        self._config: dict[str, Any] = get_default_config(self.paths)

    def attach_settings_repository(self, settings_repo: "SettingsRepository") -> None:
        """Attach a SQLite settings repository to synchronize persistent settings."""
        self._settings_repo = settings_repo

    @property
    def config(self) -> dict[str, Any]:
        """Return a shallow copy of the current configuration."""
        return dict(self._config)

    def get(self, key: str, default: Any = None) -> Any:
        """Return a configuration value by key."""
        return self._config.get(key, default)

    def load(self) -> dict[str, Any]:
        """Load configuration from disk, falling back to defaults for missing or invalid entries."""
        merged = get_default_config(self.paths)

        if not self.config_path.exists():
            self._config = merged
            return self.config

        try:
            raw_text = self.config_path.read_text(encoding="utf-8")
            parsed = json.loads(raw_text)
        except (OSError, json.JSONDecodeError) as exc:
            logger.warning(
                "Failed to read config '%s' (%s); using defaults.", self.config_path, exc
            )
            self._config = merged
            return self.config

        if not isinstance(parsed, dict):
            logger.warning("Config '%s' must be a JSON object; using defaults.", self.config_path)
            self._config = merged
            return self.config

        for key, value in parsed.items():
            if _is_secret_key(key):
                logger.warning("Ignoring secret-like key '%s' in config file.", key)
                continue

            is_valid, normalized = _validate_value(key, value)
            if is_valid:
                merged[key] = normalized
            else:
                logger.warning("Invalid config value for '%s'; keeping default.", key)

        if self._settings_repo is not None:
            for record in self._settings_repo.list_settings():
                if _is_secret_key(record.key):
                    continue
                is_valid, normalized = _validate_value(record.key, record.value)
                if is_valid:
                    merged[record.key] = normalized

        self._config = merged
        return self.config

    def save(self, config: dict[str, Any] | None = None) -> dict[str, Any]:
        """Persist validated non-secret configuration to disk."""
        source = dict(config) if config is not None else dict(self._config)
        sanitized: dict[str, Any] = {}

        for key, value in source.items():
            if _is_secret_key(key):
                raise ValueError(f"Refusing to store secret-like key '{key}' in config file.")
            is_valid, normalized = _validate_value(key, value)
            if not is_valid:
                raise ValueError(f"Invalid configuration value for '{key}': {value!r}")
            sanitized[key] = normalized

        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.config_path.write_text(json.dumps(sanitized, indent=2) + "\n", encoding="utf-8")
        if self._settings_repo is not None:
            for key, value in sanitized.items():
                if isinstance(value, (str, int, float, bool)):
                    self._settings_repo.set_setting(key, value)
        self._config = sanitized
        return self.config

    def update(self, updates: dict[str, Any], *, persist: bool = True) -> dict[str, Any]:
        """Validate and merge updates into the existing configuration."""
        candidate = dict(self._config)
        for key, value in updates.items():
            if _is_secret_key(key):
                raise ValueError(f"Refusing to store secret-like key '{key}' in config file.")
            is_valid, normalized = _validate_value(key, value)
            if not is_valid:
                raise ValueError(f"Invalid configuration value for '{key}': {value!r}")
            candidate[key] = normalized

        if persist:
            return self.save(candidate)

        self._config = candidate
        return self.config
