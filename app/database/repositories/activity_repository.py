"""Repository for structured activity logs."""

from app.database.models.activity import ActivityLogEntry
from app.database.repositories.base import BaseRepository


class ActivityRepository(BaseRepository):
    """CRUD operations for activity_logs."""

    @staticmethod
    def _row_to_model(row) -> ActivityLogEntry:
        return ActivityLogEntry(
            id=row["id"],
            level=row["level"],
            module=row["module"],
            message=row["message"],
            created_at=row["created_at"],
        )

    def record(self, level: str, module: str, message: str) -> ActivityLogEntry:
        """Insert a structured activity log entry."""
        now = self._now_iso()
        with self._db.transaction() as conn:
            cursor = conn.execute(
                """
                INSERT INTO activity_logs (level, module, message, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (level.upper(), module, message, now),
            )
            entry_id = cursor.lastrowid

        row = self._fetchone("SELECT * FROM activity_logs WHERE id = ?", (entry_id,))
        assert row is not None
        return self._row_to_model(row)

    def list_recent(
        self,
        *,
        limit: int = 100,
        level: str | None = None,
    ) -> list[ActivityLogEntry]:
        """Fetch recent activity logs ordered newest first."""
        if level is None:
            rows = self._fetchall(
                "SELECT * FROM activity_logs ORDER BY id DESC LIMIT ?",
                (limit,),
            )
        else:
            rows = self._fetchall(
                "SELECT * FROM activity_logs WHERE level = ? ORDER BY id DESC LIMIT ?",
                (level.upper(), limit),
            )
        return [self._row_to_model(row) for row in rows]
