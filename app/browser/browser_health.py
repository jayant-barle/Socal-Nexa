"""Browser lifecycle states and on-demand health checks."""

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.browser.browser_session import BrowserSession


class BrowserState(StrEnum):
    """Explicit browser lifecycle states."""

    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    STOPPING = "stopping"
    ERROR = "error"


@dataclass(frozen=True)
class BrowserHealthStatus:
    """Point-in-time browser health report."""

    state: BrowserState
    is_running: bool
    is_responsive: bool
    profile_dir: str | None
    last_error: str | None = None


def check_browser_health(
    state: BrowserState,
    session: "BrowserSession | None",
    profile_dir: Path | None,
    last_error: str | None,
) -> BrowserHealthStatus:
    """Evaluate browser availability and responsiveness without continuous polling."""
    is_running = state == BrowserState.RUNNING and session is not None and session.is_alive()
    is_responsive = bool(is_running and session is not None and session.is_responsive())
    return BrowserHealthStatus(
        state=state,
        is_running=is_running,
        is_responsive=is_responsive,
        profile_dir=str(profile_dir) if profile_dir is not None else None,
        last_error=last_error,
    )
