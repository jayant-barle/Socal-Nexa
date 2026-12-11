"""Facebook authentication and Page selection integration."""

from app.integrations.facebook.account_service import FacebookAccountService
from app.integrations.facebook.auth_detector import (
    AuthDetectionResult,
    AuthStatus,
    detect_auth_state,
    extract_account_info,
)
from app.integrations.facebook.exceptions import (
    FacebookAuthError,
    FacebookIntegrationError,
    FacebookPageDiscoveryError,
    FacebookPageValidationError,
    FacebookSessionExpiredError,
    FacebookVerificationRequiredError,
)
from app.integrations.facebook.facebook_auth import FACEBOOK_LOGIN_URL, FacebookAuthWorkflow
from app.integrations.facebook.page_discovery import (
    YOUR_PAGES_URL,
    DiscoveredPage,
    discover_accessible_pages,
    validate_manual_page_url,
)

__all__ = [
    "AuthDetectionResult",
    "AuthStatus",
    "DiscoveredPage",
    "FACEBOOK_LOGIN_URL",
    "FacebookAccountService",
    "FacebookAuthError",
    "FacebookAuthWorkflow",
    "FacebookIntegrationError",
    "FacebookPageDiscoveryError",
    "FacebookPageValidationError",
    "FacebookSessionExpiredError",
    "FacebookVerificationRequiredError",
    "YOUR_PAGES_URL",
    "detect_auth_state",
    "discover_accessible_pages",
    "extract_account_info",
    "validate_manual_page_url",
]
