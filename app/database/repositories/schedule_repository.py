"""Repository for publishing schedules."""

from app.database.exceptions import ValidationError
from app.database.models.schedule import ScheduleConfig
from app.database.repositories.base import BaseRepository


class ScheduleRepository(BaseRepository):
    """CRUD operations for schedules."""

    @staticmethod
    def _row_to_model(row) -> ScheduleConfig:
        return ScheduleConfig(
            id=row["id"],
            name=row["name"],
            daily_limit=row["daily_limit"],
            preferred_times=row["preferred_times"],
            is_active=bool(row["is_active"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def save_schedule(
        self,
        name: str,
        *,
        daily_limit: int = 3,
        preferred_times: str = "[]",
        is_active: bool = False,
    ) -> ScheduleConfig:
        """Insert or update a named schedule configuration."""
        if not name.strip():
            raise ValidationError("Schedule name must be non-empty.")
        if daily_limit < 0:
            raise ValidationError("daily_limit cannot be negative.")

        now = self._now_iso()
        with self._db.transaction() as conn:
            conn.execute(
                """
                INSERT INTO schedules (
                    name, daily_limit, preferred_times, is_active, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    daily_limit = excluded.daily_limit,
                    preferred_times = excluded.preferred_times,
                    is_active = excluded.is_active,
                    updated_at = excluded.updated_at
                """,
                (name.strip(), daily_limit, preferred_times, int(is_active), now, now),
            )

        row = self._fetchone("SELECT * FROM schedules WHERE name = ?", (name.strip(),))
        assert row is not None
        return self._row_to_model(row)

    def list_schedules(self, *, active_only: bool = False) -> list[ScheduleConfig]:
        """List stored schedule configurations."""
        query = (
            "SELECT * FROM schedules WHERE is_active = 1 ORDER BY id"
            if active_only
            else "SELECT * FROM schedules ORDER BY id"
        )
        return [self._row_to_model(row) for row in self._fetchall(query)]
