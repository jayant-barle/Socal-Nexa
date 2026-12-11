"""Centralized path resolution and directory management."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AppPaths:
    """Resolved application directory paths."""

    root_dir: Path
    data_dir: Path
    logs_dir: Path
    media_dir: Path
    config_dir: Path
    backups_dir: Path


def get_app_root() -> Path:
    """Return the project root directory without relying on the current working directory."""
    return Path(__file__).resolve().parents[2]


def resolve_paths(
    root_dir: Path | str | None = None,
    *,
    ensure_dirs: bool = False,
) -> AppPaths:
    """Resolve all standard application directories from a root directory."""
    base = Path(root_dir).resolve() if root_dir is not None else get_app_root()
    paths = AppPaths(
        root_dir=base,
        data_dir=base / "data",
        logs_dir=base / "logs",
        media_dir=base / "media",
        config_dir=base / "config",
        backups_dir=base / "backups",
    )
    if ensure_dirs:
        ensure_directories(paths)
    return paths


def ensure_directories(paths: AppPaths) -> None:
    """Create all required application directories if they do not exist."""
    for directory in (
        paths.data_dir,
        paths.logs_dir,
        paths.media_dir,
        paths.config_dir,
        paths.backups_dir,
    ):
        directory.mkdir(parents=True, exist_ok=True)
