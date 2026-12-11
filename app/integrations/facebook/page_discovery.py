"""Facebook Page discovery and manual Page URL verification."""

import re
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse

from app.integrations.facebook.auth_detector import AuthStatus, detect_auth_state
from app.integrations.facebook.exceptions import (
    FacebookPageDiscoveryError,
    FacebookPageValidationError,
    FacebookSessionExpiredError,
)

YOUR_PAGES_URL = "https://www.facebook.com/pages/?category=your_pages"

_RESERVED_PATHS = (
    "",
    "login",
    "login.php",
    "checkpoint",
    "recover",
    "pages",
    "groups",
    "events",
    "watch",
    "marketplace",
    "gaming",
    "settings",
    "help",
)


@dataclass(frozen=True)
class DiscoveredPage:
    """Accessible Facebook Page metadata."""

    page_id: str
    page_name: str
    page_url: str
    category: str = ""


def _extract_page_id_from_url(url: str) -> str:
    parsed = urlparse(url)
    path = parsed.path.strip("/")
    match = re.search(r"(\d{6,})", url)
    if match:
        return match.group(1)
    if path:
        return path.split("/")[0]
    return ""


def _is_valid_facebook_page_url(url: str) -> bool:
    try:
        parsed = urlparse(url.strip())
    except ValueError:
        return False
    if parsed.scheme not in ("http", "https"):
        return False
    host = (parsed.hostname or "").lower()
    if host not in ("facebook.com", "www.facebook.com", "m.facebook.com"):
        return False
    first_segment = parsed.path.strip("/").split("/")[0].lower() if parsed.path.strip("/") else ""
    if first_segment in _RESERVED_PATHS:
        return False
    return True


def discover_accessible_pages(page: Any, *, timeout_ms: int = 15000) -> list[DiscoveredPage]:
    """Discover Facebook Pages visible in the user's authenticated Your Pages view."""
    try:
        page.goto(YOUR_PAGES_URL, wait_until="domcontentloaded", timeout=timeout_ms)
    except Exception as exc:
        raise FacebookPageDiscoveryError(f"Failed to load Facebook Pages directory: {exc}") from exc

    auth = detect_auth_state(page, had_session=True)
    if auth.status in (AuthStatus.UNAUTHENTICATED, AuthStatus.SESSION_EXPIRED):
        raise FacebookSessionExpiredError(auth.reason)
    if auth.status != AuthStatus.AUTHENTICATED:
        raise FacebookPageDiscoveryError(
            f"Cannot discover Pages because session state is '{auth.status.value}'."
        )

    discovered: dict[str, DiscoveredPage] = {}
    try:
        links = page.locator('a[href*="facebook.com/"], a[href^="/"]')
        count = links.count()
        for idx in range(min(count, 100)):
            item = links.nth(idx)
            href = (item.get_attribute("href") or "").strip()
            text = (item.inner_text() or "").strip()
            if not href or not text:
                continue
            full_url = f"https://www.facebook.com{href}" if href.startswith("/") else href
            if not _is_valid_facebook_page_url(full_url):
                continue
            page_id = _extract_page_id_from_url(full_url)
            if not page_id or page_id in discovered:
                continue
            discovered[page_id] = DiscoveredPage(
                page_id=page_id,
                page_name=text.splitlines()[0][:120],
                page_url=full_url.split("?")[0],
            )
    except Exception as exc:
        raise FacebookPageDiscoveryError(
            f"Failed parsing accessible Facebook Pages: {exc}"
        ) from exc

    return list(discovered.values())


def validate_manual_page_url(
    page: Any,
    page_url: str,
    *,
    timeout_ms: int = 15000,
) -> DiscoveredPage:
    """Validate a user-supplied Facebook Page URL against the authenticated session."""
    cleaned_url = page_url.strip()
    if not _is_valid_facebook_page_url(cleaned_url):
        raise FacebookPageValidationError(
            "Enter a valid Facebook Page URL (for example, https://www.facebook.com/YourPageName)."
        )

    try:
        page.goto(cleaned_url, wait_until="domcontentloaded", timeout=timeout_ms)
    except Exception as exc:
        raise FacebookPageValidationError(f"Unable to open Facebook Page URL: {exc}") from exc

    auth = detect_auth_state(page, had_session=True)
    if auth.status in (AuthStatus.UNAUTHENTICATED, AuthStatus.SESSION_EXPIRED):
        raise FacebookSessionExpiredError(auth.reason)
    if auth.status != AuthStatus.AUTHENTICATED:
        raise FacebookPageValidationError("Session must be authenticated before validating a Page.")

    try:
        body_text = (page.locator("body").first.inner_text() or "").lower()
    except Exception:
        body_text = ""

    if "this content isn't available" in body_text or "page not found" in body_text:
        raise FacebookPageValidationError(
            "The specified Facebook Page is unavailable or not found."
        )

    final_url = str(getattr(page, "url", "") or cleaned_url).split("?")[0]
    page_id = _extract_page_id_from_url(final_url) or _extract_page_id_from_url(cleaned_url)
    if not page_id:
        raise FacebookPageValidationError("Could not determine a valid Facebook Page identifier.")

    title = ""
    try:
        heading = page.locator("h1").first
        if hasattr(heading, "inner_text"):
            title = (heading.inner_text() or "").strip()
    except Exception:
        title = ""

    if not title:
        try:
            raw_title = (page.title() or "").strip()
            title = raw_title.replace(" | Facebook", "").strip()
        except Exception:
            title = ""

    return DiscoveredPage(
        page_id=page_id,
        page_name=title or page_id,
        page_url=final_url,
    )
