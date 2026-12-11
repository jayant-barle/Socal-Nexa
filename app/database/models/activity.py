"""Activity log entry model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ActivityLogEntry:
    """Structured activity log row."""

    id: int | None
    level: str
    module: str
    message: str
    created_at: str
