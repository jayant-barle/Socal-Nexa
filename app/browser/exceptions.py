"""Browser automation exceptions."""


class BrowserError(Exception):
    """Base exception for browser automation failures."""


class BrowserNotFoundError(BrowserError):
    """Raised when no valid Google Chrome executable can be located."""


class BrowserConfigError(BrowserError):
    """Raised when browser configuration fails validation."""


class BrowserLaunchError(BrowserError):
    """Raised when launching the browser process or context fails."""


class BrowserStateError(BrowserError):
    """Raised on invalid browser lifecycle state transitions or unexpected termination."""


class ProfileLockError(BrowserError):
    """Raised when an application browser profile directory is already locked."""
