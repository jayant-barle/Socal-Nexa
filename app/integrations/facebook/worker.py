"""Dedicated single-thread Qt worker keeping all Playwright calls on one owning thread."""

import queue
import threading
from typing import Any

from PySide6.QtCore import QThread, Signal

from app.browser.browser_manager import BrowserManager
from app.integrations.facebook.auth_detector import (
    AuthDetectionResult,
    AuthStatus,
    detect_auth_state,
)
from app.integrations.facebook.exceptions import FacebookIntegrationError
from app.integrations.facebook.facebook_auth import FacebookAuthWorkflow
from app.integrations.facebook.page_discovery import (
    DiscoveredPage,
    discover_accessible_pages,
    validate_manual_page_url,
)
from app.logging.logger import get_logger

logger = get_logger("integrations.facebook.worker")


class FacebookBrowserWorker(QThread):
    """Executes all Playwright Facebook operations on one dedicated background thread."""

    status_changed = Signal(str, str)
    auth_completed = Signal(object, list)
    session_checked = Signal(object)
    pages_discovered = Signal(list)
    page_validated = Signal(object)
    disconnected = Signal()
    error_occurred = Signal(str)

    def __init__(
        self,
        browser_manager: BrowserManager,
        *,
        auth_timeout_s: float = 180.0,
        poll_interval_s: float = 1.5,
        parent: Any = None,
    ) -> None:
        super().__init__(parent)
        self._browser_manager = browser_manager
        self._auth_timeout_s = auth_timeout_s
        self._poll_interval_s = poll_interval_s
        self._tasks: queue.Queue[tuple[str, Any]] = queue.Queue()
        self._busy_lock = threading.Lock()
        self._busy = False
        self._cancel_event = threading.Event()
        self._active_page: Any = None
        self._last_auth: AuthDetectionResult | None = None

    @property
    def is_busy(self) -> bool:
        """Return True when an authentication or discovery workflow is active."""
        with self._busy_lock:
            return self._busy

    def _set_busy(self, value: bool) -> None:
        with self._busy_lock:
            self._busy = value

    def cancel_current(self) -> None:
        """Signal any active login polling loop to stop."""
        self._cancel_event.set()

    def enqueue(self, action: str, payload: Any = None) -> bool:
        """Queue a browser task unless a workflow is already in progress."""
        if action not in ("disconnect", "shutdown") and self.is_busy:
            return False
        if not self.isRunning():
            self.start()
        self._tasks.put((action, payload))
        return True

    def stop_worker(self) -> None:
        """Stop the worker thread cleanly on application shutdown."""
        self._cancel_event.set()
        if self.isRunning():
            self._tasks.put(("shutdown", None))
            self.wait(5000)

    def run(self) -> None:
        """Process queued browser actions sequentially on the Playwright-owning thread."""
        while True:
            action, payload = self._tasks.get()
            if action == "shutdown":
                if self._browser_manager.is_running():
                    self._browser_manager.stop()
                self._active_page = None
                break

            self._set_busy(True)
            self._cancel_event.clear()
            try:
                if action == "connect":
                    self._handle_connect()
                elif action == "refresh":
                    self._handle_refresh()
                elif action == "discover":
                    self._handle_discover()
                elif action == "validate_manual":
                    self._handle_validate_manual(str(payload or ""))
                elif action == "disconnect":
                    self._handle_disconnect()
            except FacebookIntegrationError as exc:
                logger.warning("Facebook workflow error: %s", exc)
                self.error_occurred.emit(str(exc))
            except Exception as exc:
                logger.error("Unexpected Facebook worker error: %s", exc)
                self.error_occurred.emit(str(exc))
            finally:
                self._set_busy(False)

    def _handle_connect(self) -> None:
        self.status_changed.emit("Browser Starting", "info")
        workflow = FacebookAuthWorkflow(self._browser_manager)
        self._active_page = workflow.open_login_page()
        self.status_changed.emit("Waiting for Login", "info")

        def _on_poll_status(result: AuthDetectionResult) -> None:
            if result.status == AuthStatus.VERIFICATION_REQUIRED:
                self.status_changed.emit("Verification Required", "warning")
            elif result.status == AuthStatus.UNAUTHENTICATED:
                self.status_changed.emit("Waiting for Login", "info")

        auth = workflow.wait_for_authentication(
            self._active_page,
            timeout_s=self._auth_timeout_s,
            poll_interval_s=self._poll_interval_s,
            cancel_event=self._cancel_event,
            on_status=_on_poll_status,
        )
        self._last_auth = auth
        self.status_changed.emit("Discovering Pages", "info")
        pages = discover_accessible_pages(self._active_page)
        self.auth_completed.emit(auth, pages)

    def _handle_refresh(self) -> None:
        if not self._browser_manager.is_running() or self._active_page is None:
            result = AuthDetectionResult(
                status=AuthStatus.SESSION_EXPIRED,
                reason="No active Chrome session. Click Connect Facebook to re-verify.",
            )
            self.session_checked.emit(result)
            return

        self._active_page.goto("https://www.facebook.com/", wait_until="domcontentloaded")
        result = detect_auth_state(self._active_page, had_session=True)
        self._last_auth = result if result.status == AuthStatus.AUTHENTICATED else None
        self.session_checked.emit(result)

    def _handle_discover(self) -> None:
        if not self._browser_manager.is_running() or self._active_page is None:
            raise FacebookIntegrationError("Connect Facebook before discovering Pages.")
        self.status_changed.emit("Discovering Pages", "info")
        pages = discover_accessible_pages(self._active_page)
        self.pages_discovered.emit(pages)

    def _handle_validate_manual(self, page_url: str) -> None:
        if not self._browser_manager.is_running() or self._active_page is None:
            raise FacebookIntegrationError("Connect Facebook before validating a Page URL.")
        validated: DiscoveredPage = validate_manual_page_url(self._active_page, page_url)
        self.page_validated.emit(validated)

    def _handle_disconnect(self) -> None:
        if self._browser_manager.is_running():
            self._browser_manager.stop()
        self._active_page = None
        self._last_auth = None
        self.disconnected.emit()
