"""Interactive Facebook login workflow using the managed Playwright browser."""

import threading
import time
from collections.abc import Callable
from typing import Any

from app.browser.browser_manager import BrowserManager
from app.integrations.facebook.auth_detector import (
    AuthDetectionResult,
    AuthStatus,
    detect_auth_state,
)
from app.integrations.facebook.exceptions import (
    FacebookAuthError,
    FacebookVerificationRequiredError,
)
from app.logging.logger import get_logger

logger = get_logger("integrations.facebook.auth")

FACEBOOK_LOGIN_URL = "https://www.facebook.com/login"


class FacebookAuthWorkflow:
    """Guides interactive user login in Chrome without ever touching credentials."""

    def __init__(self, browser_manager: BrowserManager) -> None:
        self._browser_manager = browser_manager

    def open_login_page(self) -> Any:
        """Start (or reuse) the managed browser and navigate to Facebook login."""
        session = (
            self._browser_manager.get_session()
            if self._browser_manager.is_running()
            else self._browser_manager.start()
        )
        page = session.new_page()
        page.goto(FACEBOOK_LOGIN_URL, wait_until="domcontentloaded")
        logger.info("Opened official Facebook login page in managed Chrome session")
        return page

    def wait_for_authentication(
        self,
        page: Any,
        *,
        timeout_s: float = 180.0,
        poll_interval_s: float = 1.5,
        cancel_event: threading.Event | None = None,
        on_status: Callable[[AuthDetectionResult], None] | None = None,
    ) -> AuthDetectionResult:
        """Poll authentication state until verified, cancelled, disconnected, or timed out."""
        deadline = time.monotonic() + timeout_s
        last_status: AuthStatus | None = None

        while time.monotonic() < deadline:
            if cancel_event is not None and cancel_event.is_set():
                raise FacebookAuthError("Facebook login cancelled by user.")

            if not self._browser_manager.is_running():
                raise FacebookAuthError("Browser session closed before authentication completed.")

            result = detect_auth_state(page)
            if result.status != last_status and on_status is not None:
                on_status(result)
            last_status = result.status

            if result.status == AuthStatus.AUTHENTICATED:
                logger.info("Verified authenticated Facebook browser session")
                return result

            time.sleep(poll_interval_s)

        if last_status == AuthStatus.VERIFICATION_REQUIRED:
            raise FacebookVerificationRequiredError(
                "Timed out waiting for Facebook verification checkpoint to complete."
            )
        raise FacebookAuthError("Timed out waiting for interactive Facebook login.")
