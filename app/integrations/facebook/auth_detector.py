"""Non-intrusive Facebook authentication state detection from visible browser UI signals."""

import re
from dataclasses import dataclass
from enum import StrEnum
from typing import Any
from urllib.parse import urlparse


class AuthStatus(StrEnum):
    """Detected Facebook session authentication states."""

    UNAUTHENTICATED = "unauthenticated"
    AUTHENTICATED = "authenticated"
    VERIFICATION_REQUIRED = "verification_required"
    SESSION_EXPIRED = "session_expired"
    AMBIGUOUS = "ambiguous"


@dataclass(frozen=True)
class AuthDetectionResult:
    """Result of inspecting the current Facebook browser page."""

    status: AuthStatus
    reason: str
    account_name: str | None = None
    account_id: str | None = None


_VERIFICATION_MARKERS = (
    "/checkpoint",
    "/two_step_verification",
    "/recover",
    "login/identify",
)

_LOGIN_MARKERS = ("/login", "login.php")

_AUTH_SELECTORS = (
    '[aria-label="Your profile"]',
    '[aria-label="Account"]',
    '[aria-label="Messenger"]',
    '[aria-label="Notifications"]',
    'a[href*="/me"]',
)


def _has_selector(page: Any, selector: str) -> bool:
    try:
        locator = page.locator(selector)
        return locator.count() > 0
    except Exception:
        return False


def _safe_url(page: Any) -> str:
    try:
        return str(getattr(page, "url", "") or "")
    except Exception:
        return ""


def _is_facebook_domain(url: str) -> bool:
    try:
        host = (urlparse(url).hostname or "").lower()
    except ValueError:
        return False
    return host == "facebook.com" or host.endswith(".facebook.com")


def extract_account_info(page: Any) -> tuple[str | None, str | None]:
    """Safely extract visible account display name and public identifier if exposed."""
    name: str | None = None
    account_id: str | None = None

    for selector in ('[aria-label="Your profile"] span', 'a[href*="/me"]'):
        try:
            locator = page.locator(selector).first
            if hasattr(locator, "inner_text"):
                text = (locator.inner_text() or "").strip()
                if text and len(text) <= 120:
                    name = text
                    break
        except Exception:
            continue

    try:
        profile_link = page.locator('a[href*="facebook.com/profile.php"], a[href*="/me"]').first
        if hasattr(profile_link, "get_attribute"):
            href = profile_link.get_attribute("href") or ""
            match = re.search(r"id=(\d+)", href)
            if match:
                account_id = match.group(1)
    except Exception:
        pass

    return name, account_id


def detect_auth_state(page: Any, *, had_session: bool = False) -> AuthDetectionResult:
    """Detect whether the controlled browser page is authenticated, unauthenticated, or gated."""
    url = _safe_url(page)
    lowered = url.lower()

    if not _is_facebook_domain(url):
        return AuthDetectionResult(
            status=AuthStatus.AMBIGUOUS,
            reason="Browser is not currently on an official Facebook domain.",
        )

    if any(marker in lowered for marker in _VERIFICATION_MARKERS):
        return AuthDetectionResult(
            status=AuthStatus.VERIFICATION_REQUIRED,
            reason="Facebook checkpoint or multi-factor verification is required.",
        )

    has_login_form = _has_selector(page, 'input[name="email"]') and _has_selector(
        page, 'input[name="pass"]'
    )
    if any(marker in lowered for marker in _LOGIN_MARKERS) or has_login_form:
        if had_session:
            return AuthDetectionResult(
                status=AuthStatus.SESSION_EXPIRED,
                reason="Facebook session expired and returned to the login screen.",
            )
        return AuthDetectionResult(
            status=AuthStatus.UNAUTHENTICATED,
            reason="Waiting for interactive user login on Facebook.",
        )

    if any(_has_selector(page, sel) for sel in _AUTH_SELECTORS):
        name, account_id = extract_account_info(page)
        return AuthDetectionResult(
            status=AuthStatus.AUTHENTICATED,
            reason="Positive authenticated Facebook navigation controls detected.",
            account_name=name,
            account_id=account_id,
        )

    return AuthDetectionResult(
        status=AuthStatus.AMBIGUOUS,
        reason="Unable to positively confirm Facebook authentication state.",
    )
