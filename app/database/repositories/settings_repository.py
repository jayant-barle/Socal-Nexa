"""Repository for persistent typed application settings."""

from typing import Any

from app.config.defaults import SECRET_KEY_MARKERS
from app.database.exceptions import ValidationError
from app.database.models.settings import SettingRecord
from app.database.repositories.base import BaseRepository

SettingValue = str | int | float | bool


def _serialize_setting(value: Any) -> tuple[str, str]:
    if isinstance(value, bool):
        return ("true" if value else "false"), "bool"
    if isinstance(value, int):
        return str(value), "int"
    if isinstance(value, float):
        return str(value), "float"
    if isinstance(value, str):
        return value, "str"
    raise ValidationError(f"Unsupported setting value type: {type(value).__name__}")


def _deserialize_setting(raw: str, value_type: str) -> SettingValue:
    if value_type == "bool":
        return raw.lower() == "true"
    if value_type == "int":
        return int(raw)
    if value_type == "float":
        return float(raw)
    return raw


class SettingsRepository(BaseRepository):
    """CRUD operations for typed key/value settings in SQLite."""

    @staticmethod
    def _validate_key(key: str) -> str:
        cleaned = key.strip() if isinstance(key, str) else ""
        if not cleaned:
            raise ValidationError("Setting key must be a non-empty string.")
        lowered = cleaned.lower()
        if any(marker in lowered for marker in SECRET_KEY_MARKERS):
            raise ValidationError(f"Refusing to store secret-like setting key '{cleaned}'.")
        return cleaned

    def set_setting(self, key: str, value: SettingValue) -> SettingRecord:
        """Create or update a typed setting."""
        cleaned_key = self._validate_key(key)
        raw_value, value_type = _serialize_setting(value)
        now = self._now_iso()

        with self._db.transaction() as conn:
            conn.execute(
                """
                INSERT INTO settings (key, value, value_type, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET
                    value = excluded.value,
                    value_type = excluded.value_type,
                    updated_at = excluded.updated_at
                """,
                (cleaned_key, raw_value, value_type, now, now),
            )

        record = self.get_record(cleaned_key)
        assert record is not None
        return record

    def get_record(self, key: str) -> SettingRecord | None:
        """Fetch a full SettingRecord by key."""
        row = self._fetchone("SELECT * FROM settings WHERE key = ?", (key,))
        if row is None:
            return None
        return SettingRecord(
            id=row["id"],
            key=row["key"],
            value=_deserialize_setting(row["value"], row["value_type"]),
            value_type=row["value_type"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def get_value(self, key: str, default: Any = None) -> Any:
        """Return the typed value for a setting key, or default if missing."""
        record = self.get_record(key)
        return record.value if record is not None else default

    def list_settings(self) -> list[SettingRecord]:
        """Return all stored settings ordered by key."""
        rows = self._fetchall("SELECT * FROM settings ORDER BY key")
        return [
            SettingRecord(
                id=row["id"],
                key=row["key"],
                value=_deserialize_setting(row["value"], row["value_type"]),
                value_type=row["value_type"],
                created_at=row["created_at"],
                updated_at=row["updated_at"],
            )
            for row in rows
        ]

    def delete_setting(self, key: str) -> bool:
        """Delete a setting by key. Returns True if a row was removed."""
        with self._db.transaction() as conn:
            cursor = conn.execute("DELETE FROM settings WHERE key = ?", (key,))
            return cursor.rowcount > 0
