"""Service coordinating Facebook session state, Page selection, and database persistence."""

from datetime import UTC, datetime
from typing import Any

from app.browser.browser_manager import BrowserManager
from app.database.models.facebook_account import FacebookAccount
from app.database.repositories.account_repository import AccountRepository
from app.integrations.facebook.auth_detector import (
    AuthDetectionResult,
    AuthStatus,
    detect_auth_state,
)
from app.integrations.facebook.exceptions import FacebookSessionExpiredError
from app.integrations.facebook.page_discovery import (
    DiscoveredPage,
    discover_accessible_pages,
    validate_manual_page_url,
)
from app.logging.logger import get_logger

logger = get_logger("integrations.facebook.service")


class FacebookAccountService:
    """Coordinates Facebook authentication verification, Page selection, and safe disconnect."""

    def __init__(
        self,
        browser_manager: BrowserManager,
        account_repo: AccountRepository,
    ) -> None:
        self._browser_manager = browser_manager
        self._account_repo = account_repo

    def get_saved_account(self) -> FacebookAccount | None:
        """Return the currently connected Facebook Page record from SQLite, if any."""
        return self._account_repo.get_connected_account()

    def verify_active_session(self, page: Any | None = None) -> AuthDetectionResult:
        """Check whether the managed browser currently holds an authenticated session."""
        if not self._browser_manager.is_running():
            return AuthDetectionResult(
                status=AuthStatus.SESSION_EXPIRED,
                reason="Managed browser is not running.",
            )
        target_page = page
        if target_page is None:
            session = self._browser_manager.get_session()
            target_page = session.new_page()
            target_page.goto("https://www.facebook.com/", wait_until="domcontentloaded")
        return detect_auth_state(target_page, had_session=True)

    def discover_pages(self, page: Any) -> list[DiscoveredPage]:
        """Discover accessible Facebook Pages using the authenticated browser page."""
        return discover_accessible_pages(page)

    def validate_and_select_manual_page(
        self,
        page: Any,
        page_url: str,
        auth_result: AuthDetectionResult | None = None,
    ) -> FacebookAccount:
        """Validate a manual Page URL against the live session and persist it."""
        validated = validate_manual_page_url(page, page_url)
        return self.confirm_page_selection(validated, auth_result=auth_result)

    def confirm_page_selection(
        self,
        selected_page: DiscoveredPage,
        *,
        auth_result: AuthDetectionResult | None = None,
    ) -> FacebookAccount:
        """Persist an explicitly confirmed Facebook Page without storing secrets."""
        if auth_result is not None and auth_result.status != AuthStatus.AUTHENTICATED:
            raise FacebookSessionExpiredError(
                "Cannot save Page selection without a verified authenticated session."
            )

        self._account_repo.disconnect_all()
        now = datetime.now(UTC).isoformat()
        account = self._account_repo.upsert_account(
            selected_page.page_id,
            selected_page.page_name,
            connection_status="connected",
            account_id=auth_result.account_id if auth_result else None,
            account_display_name=auth_result.account_name if auth_result else None,
            page_url=selected_page.page_url,
            browser_profile_ref=str(self._browser_manager.profile_dir),
            last_verified_at=now,
        )
        logger.info(
            "Confirmed Facebook Page selection: %s (%s)", account.page_name, account.page_id
        )
        return account

    def disconnect(self, *, close_browser: bool = True) -> int:
        """Mark saved Facebook Pages disconnected while preserving the browser profile."""
        updated = self._account_repo.disconnect_all()
        if close_browser and self._browser_manager.is_running():
            self._browser_manager.stop()
        logger.info("Disconnected Facebook account state (records updated=%d)", updated)
        return updated
