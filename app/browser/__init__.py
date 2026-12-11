"""Chrome browser automation foundation package."""

from app.browser.browser_config import BrowserConfig
from app.browser.browser_detector import detect_chrome_executable
from app.browser.browser_health import BrowserHealthStatus, BrowserState
from app.browser.browser_manager import BrowserManager, ProfileLock
from app.browser.browser_session import BrowserSession
from app.browser.exceptions import (
    BrowserConfigError,
    BrowserError,
    BrowserLaunchError,
    BrowserNotFoundError,
    BrowserStateError,
    ProfileLockError,
)

__all__ = [
    "BrowserConfig",
    "BrowserConfigError",
    "BrowserError",
    "BrowserHealthStatus",
    "BrowserLaunchError",
    "BrowserManager",
    "BrowserNotFoundError",
    "BrowserSession",
    "BrowserState",
    "BrowserStateError",
    "ProfileLock",
    "ProfileLockError",
    "detect_chrome_executable",
]
