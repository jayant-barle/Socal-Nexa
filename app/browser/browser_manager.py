"""Browser lifecycle manager, profile locking, and safe shutdown."""

import os
from collections.abc import Callable
from pathlib import Path
from typing import Any

from app.browser.browser_config import BrowserConfig
from app.browser.browser_detector import detect_chrome_executable
from app.browser.browser_health import BrowserHealthStatus, BrowserState, check_browser_health
from app.browser.browser_session import BrowserSession
from app.browser.exceptions import (
    BrowserLaunchError,
    BrowserStateError,
    ProfileLockError,
)
from app.logging.logger import get_logger
from app.utils.paths import AppPaths, resolve_paths

logger = get_logger("browser")


def _default_playwright_factory() -> Any:
    from playwright.sync_api import sync_playwright

    return sync_playwright()


class ProfileLock:
    """Exclusive file lock preventing concurrent use of an app-owned browser profile."""

    def __init__(self, profile_dir: Path) -> None:
        self.lock_path = profile_dir / ".social_nexa.lock"
        self._fd: int | None = None

    def acquire(self) -> None:
        """Acquire the profile lock or raise ProfileLockError if already locked."""
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            self._fd = os.open(self.lock_path, os.O_CREAT | os.O_EXCL | os.O_RDWR)
            os.write(self._fd, str(os.getpid()).encode("ascii"))
        except FileExistsError as exc:
            raise ProfileLockError(
                f"Browser profile directory is already locked: {self.lock_path.parent}"
            ) from exc
        except OSError as exc:
            raise ProfileLockError(
                f"Unable to lock browser profile '{self.lock_path}': {exc}"
            ) from exc

    def release(self) -> None:
        """Release and remove the profile lock file."""
        if self._fd is not None:
            try:
                os.close(self._fd)
            except OSError:
                pass
            self._fd = None
        if self.lock_path.exists():
            try:
                self.lock_path.unlink()
            except OSError:
                pass


class BrowserManager:
    """Coordinates Chrome detection, profile locking, startup, health checks, and shutdown."""

    def __init__(
        self,
        config: BrowserConfig | None = None,
        *,
        paths: AppPaths | None = None,
        playwright_factory: Callable[[], Any] | None = None,
    ) -> None:
        self.paths = paths if paths is not None else resolve_paths()
        self.config = config if config is not None else BrowserConfig()
        self._playwright_factory = (
            playwright_factory if playwright_factory is not None else _default_playwright_factory
        )
        self._state = BrowserState.STOPPED
        self._session: BrowserSession | None = None
        self._lock: ProfileLock | None = None
        self._last_error: str | None = None

    @property
    def state(self) -> BrowserState:
        """Return the current browser lifecycle state."""
        return self._state

    @property
    def profile_dir(self) -> Path:
        """Return the application-owned persistent browser profile directory."""
        if self.config.profile_dir is not None:
            return Path(self.config.profile_dir).resolve()
        return (self.paths.data_dir / "browser_profile").resolve()

    def is_running(self) -> bool:
        """Return True if the browser is currently running and connected."""
        if self._state != BrowserState.RUNNING or self._session is None:
            return False
        if not self._session.is_alive():
            self._handle_unexpected_termination()
            return False
        return True

    def start(self) -> BrowserSession:
        """Launch Chrome with a dedicated persistent profile and return the active session."""
        if self._state in (BrowserState.STARTING, BrowserState.RUNNING):
            raise BrowserStateError(f"Cannot start browser while state is '{self._state.value}'.")

        self._state = BrowserState.STARTING
        self._last_error = None
        playwright_cm: Any = None
        playwright_obj: Any = None
        lock: ProfileLock | None = None

        try:
            self.config.validate()
            executable = detect_chrome_executable(self.config.executable_path)

            profile = self.profile_dir
            profile.mkdir(parents=True, exist_ok=True)
            lock = ProfileLock(profile)
            lock.acquire()
            self._lock = lock

            playwright_cm = self._playwright_factory()
            playwright_obj = playwright_cm.start()

            context = playwright_obj.chromium.launch_persistent_context(
                user_data_dir=str(profile),
                executable_path=str(executable),
                headless=self.config.headless,
                viewport={
                    "width": self.config.window_width,
                    "height": self.config.window_height,
                },
                args=list(self.config.extra_args),
                timeout=self.config.startup_timeout_ms,
            )

            self._session = BrowserSession(
                playwright_obj,
                context,
                navigation_timeout_ms=self.config.navigation_timeout_ms,
                operation_timeout_ms=self.config.operation_timeout_ms,
                on_unexpected_close=self._handle_unexpected_termination,
            )
            self._state = BrowserState.RUNNING
            logger.info("Chrome browser started (headless=%s)", self.config.headless)
            return self._session
        except ProfileLockError:
            self._state = BrowserState.ERROR
            raise
        except Exception as exc:
            self._last_error = str(exc)
            self._state = BrowserState.ERROR
            if playwright_obj is not None:
                try:
                    playwright_obj.stop()
                except Exception:
                    pass
            if lock is not None:
                lock.release()
                self._lock = None
            logger.error("Failed to start Chrome browser: %s", exc)
            if isinstance(exc, BrowserLaunchError):
                raise
            raise BrowserLaunchError(f"Failed to start Chrome browser: {exc}") from exc

    def get_session(self) -> BrowserSession:
        """Return the active BrowserSession or raise BrowserStateError if unavailable."""
        if not self.is_running() or self._session is None:
            raise BrowserStateError(
                f"Browser session is not available (state={self._state.value})."
            )
        return self._session

    def stop(self) -> None:
        """Gracefully close the active browser session and release resources."""
        if self._state == BrowserState.STOPPED and self._session is None:
            return

        self._state = BrowserState.STOPPING
        try:
            if self._session is not None:
                try:
                    self._session.close()
                finally:
                    self._session = None
        finally:
            if self._lock is not None:
                self._lock.release()
                self._lock = None
            self._state = BrowserState.STOPPED
            logger.info("Chrome browser stopped")

    def health_check(self) -> BrowserHealthStatus:
        """Return current browser health status, detecting unexpected termination."""
        if self._state == BrowserState.RUNNING and (
            self._session is None or not self._session.is_alive()
        ):
            self._handle_unexpected_termination()
        return check_browser_health(
            state=self._state,
            session=self._session,
            profile_dir=self.profile_dir,
            last_error=self._last_error,
        )

    def _handle_unexpected_termination(self) -> None:
        if self._state in (BrowserState.STOPPING, BrowserState.STOPPED):
            return
        self._last_error = "Browser terminated unexpectedly."
        self._state = BrowserState.ERROR
        self._session = None
        if self._lock is not None:
            self._lock.release()
            self._lock = None
        logger.warning("Detected unexpected Chrome browser termination")
