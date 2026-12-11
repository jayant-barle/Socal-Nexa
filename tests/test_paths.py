"""Tests for centralized path resolution and directory creation."""

from pathlib import Path

from app.utils.paths import AppPaths, ensure_directories, get_app_root, resolve_paths


def test_get_app_root_ignores_cwd(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    root = get_app_root()
    assert root.name == "Socal Nexa"
    assert (root / "app" / "utils" / "paths.py").exists()


def test_resolve_paths_from_custom_root(tmp_path: Path) -> None:
    paths = resolve_paths(root_dir=tmp_path)
    assert isinstance(paths, AppPaths)
    assert paths.root_dir == tmp_path.resolve()
    assert paths.data_dir == tmp_path.resolve() / "data"
    assert paths.logs_dir == tmp_path.resolve() / "logs"
    assert paths.media_dir == tmp_path.resolve() / "media"
    assert paths.config_dir == tmp_path.resolve() / "config"
    assert paths.backups_dir == tmp_path.resolve() / "backups"


def test_ensure_directories_creates_all_dirs(tmp_path: Path) -> None:
    paths = resolve_paths(root_dir=tmp_path, ensure_dirs=True)
    for directory in (
        paths.data_dir,
        paths.logs_dir,
        paths.media_dir,
        paths.config_dir,
        paths.backups_dir,
    ):
        assert directory.is_dir()

    # Calling again is idempotent.
    ensure_directories(paths)
    assert paths.data_dir.is_dir()
