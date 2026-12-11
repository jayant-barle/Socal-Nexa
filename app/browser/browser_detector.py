"""Windows Google Chrome executable detection."""

import os
import shutil
from pathlib import Path

from app.browser.exceptions import BrowserNotFoundError


def _candidate_windows_paths() -> list[Path]:
    """Return standard Windows installation paths for Google Chrome."""
    candidates: list[Path] = []
    for env_var in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        base = os.environ.get(env_var)
        if base:
            candidates.append(Path(base) / "Google" / "Chrome" / "Application" / "chrome.exe")
    return candidates


def _query_windows_registry() -> Path | None:
    """Query Windows App Paths registry for chrome.exe if winreg is available."""
    try:
        import winreg
    except ImportError:
        return None

    subkey = r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe"
    for root in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            with winreg.OpenKey(root, subkey) as key:
                value, _ = winreg.QueryValueEx(key, None)
                if isinstance(value, str) and value.strip():
                    return Path(value.strip())
        except OSError:
            continue
    return None


def detect_chrome_executable(preferred_path: Path | str | None = None) -> Path:
    """Locate and verify an installed Google Chrome executable."""
    if preferred_path is not None:
        candidate = Path(preferred_path)
        if candidate.is_file():
            return candidate
        raise BrowserNotFoundError(f"Configured Chrome executable not found: {candidate}")

    for path in _candidate_windows_paths():
        if path.is_file():
            return path

    reg_path = _query_windows_registry()
    if reg_path is not None and reg_path.is_file():
        return reg_path

    for name in ("chrome", "google-chrome"):
        which_path = shutil.which(name)
        if which_path:
            resolved = Path(which_path)
            if resolved.is_file():
                return resolved

    raise BrowserNotFoundError(
        "Google Chrome executable could not be found. Install Google Chrome or configure "
        "a valid executable path."
    )
