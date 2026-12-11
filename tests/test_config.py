"""Tests for configuration loading, validation, updates, and error handling."""

import json
from pathlib import Path

import pytest

from app import __app_name__, __version__
from app.core.config_manager import ConfigManager
from app.utils.paths import resolve_paths


def test_default_configuration_loading(tmp_path: Path) -> None:
    paths = resolve_paths(root_dir=tmp_path, ensure_dirs=True)
    manager = ConfigManager(paths=paths)
    config = manager.load()

    assert config["app_name"] == __app_name__
    assert config["app_version"] == __version__
    assert config["logging_level"] == "INFO"
    assert config["theme"] == "system"
    assert config["media_dir"] == str(paths.media_dir)
    assert config["database_dir"] == str(paths.data_dir)
    assert config["automation_enabled"] is False


def test_configuration_update_and_persistence(tmp_path: Path) -> None:
    paths = resolve_paths(root_dir=tmp_path, ensure_dirs=True)
    manager = ConfigManager(paths=paths)
    manager.load()

    updated = manager.update({"logging_level": "debug", "theme": "DARK", "custom_flag": True})
    assert updated["logging_level"] == "DEBUG"
    assert updated["theme"] == "dark"
    assert updated["custom_flag"] is True
    assert updated["app_name"] == __app_name__

    reloaded = ConfigManager(paths=paths).load()
    assert reloaded["logging_level"] == "DEBUG"
    assert reloaded["theme"] == "dark"
    assert reloaded["custom_flag"] is True


def test_configuration_validation_rejects_invalid_updates(tmp_path: Path) -> None:
    paths = resolve_paths(root_dir=tmp_path, ensure_dirs=True)
    manager = ConfigManager(paths=paths)
    manager.load()

    with pytest.raises(ValueError, match="Invalid configuration value"):
        manager.update({"logging_level": "TRACE"})

    with pytest.raises(ValueError, match="Invalid configuration value"):
        manager.update({"theme": "neon"})

    with pytest.raises(ValueError, match="Invalid configuration value"):
        manager.update({"automation_enabled": "yes"})

    with pytest.raises(ValueError, match="Refusing to store secret-like key"):
        manager.update({"fb_access_token": "secret123"})


def test_invalid_config_file_falls_back_to_defaults(tmp_path: Path) -> None:
    paths = resolve_paths(root_dir=tmp_path, ensure_dirs=True)
    config_file = paths.config_dir / "settings.json"
    config_file.write_text("{not valid json", encoding="utf-8")

    manager = ConfigManager(config_path=config_file, paths=paths)
    loaded = manager.load()
    assert loaded["app_name"] == __app_name__
    assert loaded["logging_level"] == "INFO"


def test_partial_invalid_values_and_secret_keys_are_ignored_on_load(tmp_path: Path) -> None:
    paths = resolve_paths(root_dir=tmp_path, ensure_dirs=True)
    config_file = paths.config_dir / "settings.json"
    config_file.write_text(
        json.dumps(
            {
                "logging_level": "INVALID",
                "theme": "light",
                "api_key": "should-not-load",
                "existing_setting": "preserved",
            }
        ),
        encoding="utf-8",
    )

    loaded = ConfigManager(config_path=config_file, paths=paths).load()
    assert loaded["logging_level"] == "INFO"
    assert loaded["theme"] == "light"
    assert loaded["existing_setting"] == "preserved"
    assert "api_key" not in loaded
