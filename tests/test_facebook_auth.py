"""Mocked tests for Facebook authentication, Page discovery, selection, and worker UI."""

import os
import threading
from pathlib import Path
from typing import Any

import pytest
from PySide6.QtWidgets import QApplication

from app.browser.browser_manager import BrowserManager
from app.database.manager import DatabaseManager
from app.database.repositories.account_repository import AccountRepository
from app.integrations.facebook import (
    FACEBOOK_LOGIN_URL,
    AuthDetectionResult,
    AuthStatus,
    DiscoveredPage,
    FacebookAccountService,
    FacebookAuthError,
    FacebookAuthWorkflow,
    FacebookPageValidationError,
    FacebookSessionExpiredError,
    detect_auth_state,
    discover_accessible_pages,
    validate_manual_page_url,
)
from app.integrations.facebook.worker import FacebookBrowserWorker
from app.ui.pages.facebook_account import FacebookAccountPage
from app.utils.paths import resolve_paths


class FakeLocatorItem:
    def __init__(self, text: str = "", href: str = "") -> None:
        self._text = text
        self._href = href

    def inner_text(self) -> str:
        return self._text

    def get_attribute(self, name: str) -> str | None:
        return self._href if name == "href" else None


class FakeLocator:
    def __init__(self, items: list[FakeLocatorItem]) -> None:
        self._items = items

    def count(self) -> int:
        return len(self._items)

    @property
    def first(self) -> FakeLocatorItem:
        return self._items[0] if self._items else FakeLocatorItem()

    def nth(self, idx: int) -> FakeLocatorItem:
        return self._items[idx]


class FakeFacebookPage:
    def __init__(
        self,
        url: str = "https://www.facebook.com/login",
        selectors: dict[str, list[FakeLocatorItem]] | None = None,
        title_text: str = "Facebook",
    ) -> None:
        self.url = url
        self.selectors = selectors or {}
        self.visited_urls: list[str] = []
        self._title_text = title_text

    def goto(self, url: str, **_kwargs: Any) -> None:
        self.visited_urls.append(url)
        self.url = url

    def locator(self, selector: str) -> FakeLocator:
        return FakeLocator(self.selectors.get(selector, []))

    def title(self) -> str:
        return self._title_text


class FakeBrowserManager:
    def __init__(self, page: FakeFacebookPage, profile_dir: Path, *, running: bool = True) -> None:
        self._page = page
        self.profile_dir = profile_dir
        self._running = running
        self.stopped = False

    def is_running(self) -> bool:
        return self._running

    def start(self) -> Any:
        self._running = True
        return self

    def get_session(self) -> Any:
        return self

    def new_page(self) -> FakeFacebookPage:
        return self._page

    def stop(self) -> None:
        self._running = False
        self.stopped = True


def test_auth_detection_states_and_account_parsing() -> None:
    # Unauthenticated login form
    login_page = FakeFacebookPage(
        "https://www.facebook.com/login",
        {'input[name="email"]': [FakeLocatorItem()], 'input[name="pass"]': [FakeLocatorItem()]},
    )
    assert detect_auth_state(login_page).status == AuthStatus.UNAUTHENTICATED
    assert detect_auth_state(login_page, had_session=True).status == AuthStatus.SESSION_EXPIRED

    # Verification checkpoint
    checkpoint_page = FakeFacebookPage("https://www.facebook.com/checkpoint/?next")
    assert detect_auth_state(checkpoint_page).status == AuthStatus.VERIFICATION_REQUIRED

    # Reaching homepage WITHOUT positive auth signals is ambiguous, not authenticated
    ambiguous_home = FakeFacebookPage("https://www.facebook.com/")
    assert detect_auth_state(ambiguous_home).status == AuthStatus.AMBIGUOUS

    # Non-Facebook domain is ambiguous
    assert (
        detect_auth_state(FakeFacebookPage("https://example.com/")).status == AuthStatus.AMBIGUOUS
    )

    # Positive authenticated signal + visible account info
    auth_page = FakeFacebookPage(
        "https://www.facebook.com/",
        {
            '[aria-label="Your profile"]': [FakeLocatorItem()],
            '[aria-label="Your profile"] span': [FakeLocatorItem("Alex Creator")],
            'a[href*="facebook.com/profile.php"], a[href*="/me"]': [
                FakeLocatorItem("Alex Creator", "https://www.facebook.com/profile.php?id=1000999")
            ],
        },
    )
    res = detect_auth_state(auth_page)
    assert res.status == AuthStatus.AUTHENTICATED
    assert res.account_name == "Alex Creator"
    assert res.account_id == "1000999"


def test_login_workflow_navigation_disconnect_and_startup_failure(tmp_path: Path) -> None:
    page = FakeFacebookPage("https://www.facebook.com/login")
    bm = FakeBrowserManager(page, tmp_path / "profile", running=False)
    workflow = FacebookAuthWorkflow(bm)  # type: ignore[arg-type]

    opened = workflow.open_login_page()
    assert opened is page
    assert page.visited_urls[0] == FACEBOOK_LOGIN_URL

    # Browser disconnect mid-auth raises FacebookAuthError
    bm._running = False
    with pytest.raises(FacebookAuthError, match="closed"):
        workflow.wait_for_authentication(page, timeout_s=1.0, poll_interval_s=0.01)

    # Cancellation raises FacebookAuthError
    bm._running = True
    cancel = threading.Event()
    cancel.set()
    with pytest.raises(FacebookAuthError, match="cancelled"):
        workflow.wait_for_authentication(page, timeout_s=1.0, cancel_event=cancel)


def test_page_discovery_zero_one_multiple_and_manual_validation() -> None:
    # Zero pages
    empty_page = FakeFacebookPage(
        "https://www.facebook.com/",
        {'[aria-label="Your profile"]': [FakeLocatorItem()]},
    )
    assert discover_accessible_pages(empty_page) == []

    # Multiple pages
    multi_page = FakeFacebookPage(
        "https://www.facebook.com/",
        {
            '[aria-label="Your profile"]': [FakeLocatorItem()],
            'a[href*="facebook.com/"], a[href^="/"]': [
                FakeLocatorItem("Tech Daily", "https://www.facebook.com/111222333"),
                FakeLocatorItem("AI India", "/444555666"),
                FakeLocatorItem("Login Link", "https://www.facebook.com/login"),
            ],
        },
    )
    pages = discover_accessible_pages(multi_page)
    assert len(pages) == 2
    assert pages[0].page_id == "111222333"
    assert pages[1].page_name == "AI India"

    # Manual URL validation rejects invalid URL and unavailable page
    with pytest.raises(FacebookPageValidationError):
        validate_manual_page_url(multi_page, "https://notfacebook.com/page")

    unavailable = FakeFacebookPage(
        "https://www.facebook.com/MissingPage",
        {
            '[aria-label="Your profile"]': [FakeLocatorItem()],
            "body": [FakeLocatorItem("This content isn't available right now")],
        },
    )
    with pytest.raises(FacebookPageValidationError, match="unavailable"):
        validate_manual_page_url(unavailable, "https://www.facebook.com/MissingPage")

    valid_manual = FakeFacebookPage(
        "https://www.facebook.com/MyBrandPage",
        {
            '[aria-label="Your profile"]': [FakeLocatorItem()],
            "body": [FakeLocatorItem("Welcome to My Brand Page")],
            "h1": [FakeLocatorItem("My Brand Page")],
        },
    )
    validated = validate_manual_page_url(valid_manual, "https://www.facebook.com/MyBrandPage")
    assert validated.page_id == "MyBrandPage"
    assert validated.page_name == "My Brand Page"


def test_account_service_persistence_and_safe_disconnect(tmp_path: Path) -> None:
    paths = resolve_paths(root_dir=tmp_path, ensure_dirs=True)
    db = DatabaseManager(paths.data_dir / "fb_test.db")
    db.initialize()
    try:
        profile_dir = paths.data_dir / "browser_profile"
        profile_dir.mkdir(parents=True)
        (profile_dir / "prefs.json").write_text("{}", encoding="utf-8")

        repo = AccountRepository(db.connection)
        bm = FakeBrowserManager(FakeFacebookPage(), profile_dir, running=True)
        service = FacebookAccountService(bm, repo)  # type: ignore[arg-type]

        # Reject unauthenticated confirmation
        with pytest.raises(FacebookSessionExpiredError):
            service.confirm_page_selection(
                DiscoveredPage("p1", "Page One", "https://www.facebook.com/p1"),
                auth_result=AuthDetectionResult(AuthStatus.UNAUTHENTICATED, "not logged in"),
            )

        auth = AuthDetectionResult(
            AuthStatus.AUTHENTICATED,
            "ok",
            account_name="Alex Creator",
            account_id="1000999",
        )
        saved = service.confirm_page_selection(
            DiscoveredPage("p1", "Page One", "https://www.facebook.com/p1"),
            auth_result=auth,
        )
        assert saved.connection_status == "connected"
        assert saved.account_display_name == "Alex Creator"
        assert saved.page_url == "https://www.facebook.com/p1"
        assert service.get_saved_account() is not None

        # Disconnect clears connected state, stops browser, and preserves browser profile
        service.disconnect(close_browser=True)
        assert service.get_saved_account() is None
        assert bm.stopped is True
        assert (profile_dir / "prefs.json").exists()
    finally:
        db.close()


def test_worker_duplicate_prevention_and_ui_states(tmp_path: Path) -> None:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    QApplication.instance() or QApplication([])

    paths = resolve_paths(root_dir=tmp_path, ensure_dirs=True)
    db = DatabaseManager(paths.data_dir / "ui_fb.db")
    db.initialize()
    try:
        bm = BrowserManager(paths=paths)
        repo = AccountRepository(db.connection)
        service = FacebookAccountService(bm, repo)
        worker = FacebookBrowserWorker(bm)

        # Duplicate workflow prevention when worker is busy
        worker._set_busy(True)
        assert worker.enqueue("connect") is False
        worker._set_busy(False)

        page_ui = FacebookAccountPage(account_service=service, worker=worker)
        page_ui._on_auth_completed(
            AuthDetectionResult(AuthStatus.AUTHENTICATED, "Verified", "Alex", "123"),
            [DiscoveredPage("pg_1", "Demo Page", "https://www.facebook.com/pg_1")],
        )
        assert page_ui.pages_combo.isEnabled() is True
        page_ui.confirm_selected_page()
        assert "Demo Page" in page_ui.selected_page_name_label.text()

        page_ui._on_worker_error("Timed out")
        assert "Connection Error" in page_ui.connection_indicator._label.text()

        page_ui.disconnect_account()
        page_ui._on_disconnected()
        assert "Not Connected" in page_ui.connection_indicator._label.text()
        worker.stop_worker()
    finally:
        db.close()
