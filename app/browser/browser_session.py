"""Controlled wrapper around a Playwright persistent browser context."""

from collections.abc import Callable
from typing import Any


class BrowserSession:
    """Manages an active Playwright persistent context and disconnect detection."""

    def __init__(
        self,
        playwright: Any,
        context: Any,
        *,
        navigation_timeout_ms: int = 30000,
        operation_timeout_ms: int = 15000,
        on_unexpected_close: Callable[[], None] | None = None,
    ) -> None:
        self._playwright = playwright
        self._context = context
        self._navigation_timeout_ms = navigation_timeout_ms
        self._operation_timeout_ms = operation_timeout_ms
        self._on_unexpected_close = on_unexpected_close
        self._closed_intentionally = False
        self._alive = True

        self._context.set_default_navigation_timeout(navigation_timeout_ms)
        self._context.set_default_timeout(operation_timeout_ms)
        if hasattr(self._context, "on"):
            self._context.on("close", self._handle_context_close)

    def _handle_context_close(self, *_args: Any) -> None:
        self._alive = False
        if not self._closed_intentionally and self._on_unexpected_close is not None:
            self._on_unexpected_close()

    def is_alive(self) -> bool:
        """Return True if the browser context is still connected."""
        if not self._alive:
            return False
        browser = getattr(self._context, "browser", None)
        if browser is not None and hasattr(browser, "is_connected"):
            if not browser.is_connected():
                self._alive = False
                return False
        return True

    def is_responsive(self) -> bool:
        """Perform a lightweight responsiveness check against the context."""
        if not self.is_alive():
            return False
        try:
            _ = self._context.pages
            return True
        except Exception:
            self._alive = False
            return False

    def new_page(self) -> Any:
        """Open a new page inside the controlled browser context."""
        page = self._context.new_page()
        page.set_default_navigation_timeout(self._navigation_timeout_ms)
        page.set_default_timeout(self._operation_timeout_ms)
        return page

    def close(self) -> None:
        """Close the browser context and stop the Playwright driver."""
        self._closed_intentionally = True
        self._alive = False
        try:
            self._context.close()
        finally:
            self._playwright.stop()
