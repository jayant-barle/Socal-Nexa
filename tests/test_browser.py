"""Tests for Chrome browser automation foundation (fully mocked, no live Chrome required)."""

import os
from pathlib import Path
from typing import Any

import pytest
from PySide6.QtWidgets import QApplication

from app.browser import (
    BrowserConfig,
    BrowserConfigError,
    BrowserLaunchError,
    BrowserManager,
    BrowserNotFoundError,
    BrowserState,
    BrowserStateError,
    ProfileLock,
    ProfileLockError,
    detect_chrome_executable,
)
from app.core.application import SocialNexaApplication
from app.utils.paths import resolve_paths


class FakePage:
    def __init__(self) -> None:
        self.nav_timeout: int | None = None
        self.op_timeout: int | None = None

    def set_default_navigation_timeout(self, timeout: int) -> None:
        self.nav_timeout = timeout

    def set_default_timeout(self, timeout: int) -> None:
        self.op_timeout = timeout


class FakeContext:
    def __init__(self) -> None:
        self.pages: list[FakePage] = []
        self.closed = False
        self._close_callbacks: list[Any] = []
        self.nav_timeout: int | None = None
        self.op_timeout: int | None = None

    def set_default_navigation_timeout(self, timeout: int) -> None:
        self.nav_timeout = timeout

    def set_default_timeout(self, timeout: int) -> None:
        self.op_timeout = timeout

    def on(self, event: str, callback: Any) -> None:
        if event == "close":
            self._close_callbacks.append(callback)

    def new_page(self) -> FakePage:
        page = FakePage()
        self.pages.append(page)
        return page

    def trigger_unexpected_close(self) -> None:
        for cb in list(self._close_callbacks):
            cb()

    def close(self) -> None:
        self.closed = True


class FakeChromium:
    def __init__(self, *, should_fail: bool = False) -> None:
        self.should_fail = should_fail
        self.launch_kwargs: dict[str, Any] = {}
        self.context = FakeContext()

    def launch_persistent_context(self, **kwargs: Any) -> FakeContext:
        if self.should_fail:
            raise RuntimeError("chrome crashed on launch")
        self.launch_kwargs = kwargs
        return self.context


class FakePlaywright:
    def __init__(self, *, should_fail: bool = False) -> None:
        self.chromium = FakeChromium(should_fail=should_fail)
        self.stopped = False

    def start(self) -> "FakePlaywright":
        return self

    def stop(self) -> None:
        self.stopped = True


def _create_fake_chrome(tmp_path: Path) -> Path:
    chrome = tmp_path / "chrome.exe"
    chrome.write_bytes(b"fake-chrome")
    return chrome


def test_browser_config_validation(tmp_path: Path) -> None:
    chrome = _create_fake_chrome(tmp_path)
    cfg = BrowserConfig(executable_path=chrome, profile_dir=tmp_path / "profile")
    cfg.validate()

    with pytest.raises(BrowserConfigError, match="320x240"):
        BrowserConfig(window_width=200).validate()

    with pytest.raises(BrowserConfigError, match="positive integers"):
        BrowserConfig(startup_timeout_ms=0).validate()

    with pytest.raises(BrowserConfigError, match="does not exist"):
        BrowserConfig(executable_path=tmp_path / "missing.exe").validate()

    with pytest.raises(BrowserConfigError, match="personal Chrome User Data"):
        BrowserConfig(
            profile_dir=Path("C:/Users/Test/AppData/Local/Google/Chrome/User Data")
        ).validate()

    with pytest.raises(BrowserConfigError, match="not permitted"):
        BrowserConfig(extra_args=("--user-data-dir=C:/temp",)).validate()


def test_chrome_detection_paths_registry_and_missing(tmp_path: Path, monkeypatch) -> None:
    fake_pf = tmp_path / "ProgramFiles"
    chrome_exe = fake_pf / "Google" / "Chrome" / "Application" / "chrome.exe"
    chrome_exe.parent.mkdir(parents=True)
    chrome_exe.write_bytes(b"exe")

    monkeypatch.setenv("PROGRAMFILES", str(fake_pf))
    monkeypatch.delenv("PROGRAMFILES(X86)", raising=False)
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    assert detect_chrome_executable() == chrome_exe

    # Fall back to Windows registry when standard paths do not exist.
    monkeypatch.setenv("PROGRAMFILES", str(tmp_path / "EmptyPF"))
    reg_chrome = _create_fake_chrome(tmp_path)
    monkeypatch.setattr("app.browser.browser_detector._query_windows_registry", lambda: reg_chrome)
    assert detect_chrome_executable() == reg_chrome

    # Missing Chrome everywhere raises BrowserNotFoundError.
    monkeypatch.setattr("app.browser.browser_detector._query_windows_registry", lambda: None)
    monkeypatch.setattr("app.browser.browser_detector.shutil.which", lambda _name: None)
    with pytest.raises(BrowserNotFoundError):
        detect_chrome_executable()


def test_browser_lifecycle_duplicate_launch_and_graceful_shutdown(tmp_path: Path) -> None:
    chrome = _create_fake_chrome(tmp_path)
    fake_pw = FakePlaywright()
    paths = resolve_paths(root_dir=tmp_path, ensure_dirs=True)
    cfg = BrowserConfig(executable_path=chrome, headless=True)

    manager = BrowserManager(cfg, paths=paths, playwright_factory=lambda: fake_pw)
    assert manager.state == BrowserState.STOPPED
    assert manager.health_check().is_running is False

    session = manager.start()
    assert manager.state == BrowserState.RUNNING
    assert manager.is_running() is True
    assert manager.profile_dir.is_dir()
    assert (manager.profile_dir / ".social_nexa.lock").exists()

    page = session.new_page()
    assert page.nav_timeout == cfg.navigation_timeout_ms
    assert page.op_timeout == cfg.operation_timeout_ms

    health = manager.health_check()
    assert health.state == BrowserState.RUNNING
    assert health.is_running is True
    assert health.is_responsive is True

    with pytest.raises(BrowserStateError, match="Cannot start browser"):
        manager.start()

    manager.stop()
    assert manager.state == BrowserState.STOPPED
    assert fake_pw.chromium.context.closed is True
    assert fake_pw.stopped is True
    assert not (manager.profile_dir / ".social_nexa.lock").exists()
    assert manager.profile_dir.is_dir()


def test_startup_failure_and_profile_locking(tmp_path: Path) -> None:
    chrome = _create_fake_chrome(tmp_path)
    paths = resolve_paths(root_dir=tmp_path, ensure_dirs=True)
    cfg = BrowserConfig(executable_path=chrome)

    failing_pw = FakePlaywright(should_fail=True)
    manager = BrowserManager(cfg, paths=paths, playwright_factory=lambda: failing_pw)
    with pytest.raises(BrowserLaunchError):
        manager.start()
    assert manager.state == BrowserState.ERROR
    assert failing_pw.stopped is True
    assert not (manager.profile_dir / ".social_nexa.lock").exists()

    # Concurrent profile lock is rejected.
    lock = ProfileLock(manager.profile_dir)
    lock.acquire()
    try:
        manager2 = BrowserManager(cfg, paths=paths, playwright_factory=lambda: FakePlaywright())
        with pytest.raises(ProfileLockError):
            manager2.start()
    finally:
        lock.release()


def test_unexpected_termination_updates_state_and_health(tmp_path: Path) -> None:
    chrome = _create_fake_chrome(tmp_path)
    fake_pw = FakePlaywright()
    paths = resolve_paths(root_dir=tmp_path, ensure_dirs=True)
    manager = BrowserManager(
        BrowserConfig(executable_path=chrome),
        paths=paths,
        playwright_factory=lambda: fake_pw,
    )
    manager.start()

    fake_pw.chromium.context.trigger_unexpected_close()
    assert manager.state == BrowserState.ERROR
    assert not (manager.profile_dir / ".social_nexa.lock").exists()

    health = manager.health_check()
    assert health.state == BrowserState.ERROR
    assert health.is_running is False
    assert health.last_error is not None

    with pytest.raises(BrowserStateError):
        manager.get_session()


def test_application_shutdown_stops_active_browser(tmp_path: Path) -> None:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    qt_app = QApplication.instance() or QApplication([])

    paths = resolve_paths(root_dir=tmp_path, ensure_dirs=True)
    controller = SocialNexaApplication(qt_app, paths=paths)
    controller.initialize()

    # Browser is NOT launched automatically on app startup.
    assert controller.browser_health().state == BrowserState.STOPPED

    chrome = _create_fake_chrome(tmp_path)
    fake_pw = FakePlaywright()
    controller.browser_manager = BrowserManager(
        BrowserConfig(executable_path=chrome),
        paths=paths,
        playwright_factory=lambda: fake_pw,
    )
    controller.request_browser_start()
    assert controller.browser_health().is_running is True

    controller.shutdown()
    assert controller.browser_health().state == BrowserState.STOPPED
    assert fake_pw.stopped is True
