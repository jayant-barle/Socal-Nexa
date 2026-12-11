"""Facebook integration exceptions."""


class FacebookIntegrationError(Exception):
    """Base exception for Facebook authentication and Page selection failures."""


class FacebookAuthError(FacebookIntegrationError):
    """Raised when Facebook authentication fails or times out."""


class FacebookVerificationRequiredError(FacebookAuthError):
    """Raised when Facebook requires interactive verification or checkpoint."""


class FacebookSessionExpiredError(FacebookAuthError):
    """Raised when an authenticated Facebook session has expired or logged out."""


class FacebookPageDiscoveryError(FacebookIntegrationError):
    """Raised when discovering accessible Facebook Pages fails."""


class FacebookPageValidationError(FacebookIntegrationError):
    """Raised when a manually provided Facebook Page URL cannot be verified."""
