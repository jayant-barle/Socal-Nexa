"""Settings model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SettingRecord:
    """Persistent application setting row."""

    id: int | None
    key: str
    value: str | int | float | bool
    value_type: str
    created_at: str
    updated_at: str
