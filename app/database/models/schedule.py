"""Schedule configuration model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ScheduleConfig:
    """Automated publishing schedule configuration."""

    id: int | None
    name: str
    daily_limit: int
    preferred_times: str
    is_active: bool
    created_at: str
    updated_at: str
