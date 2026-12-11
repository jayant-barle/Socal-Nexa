"""Repository for publishing queue and history records."""

from app.database.exceptions import RecordNotFoundError
from app.database.models.publishing import PublishingRecord
from app.database.repositories.base import BaseRepository


class PublishingRepository(BaseRepository):
    """CRUD operations for publishing_queue."""

    @staticmethod
    def _row_to_model(row) -> PublishingRecord:
        return PublishingRecord(
            id=row["id"],
            content_post_id=row["content_post_id"],
            facebook_account_id=row["facebook_account_id"],
            status=row["status"],
            scheduled_for=row["scheduled_for"],
            published_at=row["published_at"],
            error_message=row["error_message"],
            attempt_count=row["attempt_count"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def enqueue(
        self,
        content_post_id: int,
        *,
        facebook_account_id: int | None = None,
        status: str = "pending",
        scheduled_for: str | None = None,
    ) -> PublishingRecord:
        """Add a content post to the publishing queue."""
        now = self._now_iso()
        with self._db.transaction() as conn:
            cursor = conn.execute(
                """
                INSERT INTO publishing_queue (
                    content_post_id, facebook_account_id, status,
                    scheduled_for, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (content_post_id, facebook_account_id, status, scheduled_for, now, now),
            )
            record_id = cursor.lastrowid

        row = self._fetchone("SELECT * FROM publishing_queue WHERE id = ?", (record_id,))
        assert row is not None
        return self._row_to_model(row)

    def list_by_status(self, status: str | None = None) -> list[PublishingRecord]:
        """List queue entries optionally filtered by status."""
        if status is None:
            rows = self._fetchall("SELECT * FROM publishing_queue ORDER BY id DESC")
        else:
            rows = self._fetchall(
                "SELECT * FROM publishing_queue WHERE status = ? ORDER BY id DESC",
                (status,),
            )
        return [self._row_to_model(row) for row in rows]

    def update_status(
        self,
        record_id: int,
        status: str,
        *,
        published_at: str | None = None,
        error_message: str | None = None,
        increment_attempt: bool = False,
    ) -> PublishingRecord:
        """Update queue status and attempt metadata."""
        now = self._now_iso()
        attempt_sql = "attempt_count + 1" if increment_attempt else "attempt_count"
        with self._db.transaction() as conn:
            cursor = conn.execute(
                f"""
                UPDATE publishing_queue
                SET status = ?,
                    published_at = COALESCE(?, published_at),
                    error_message = ?,
                    attempt_count = {attempt_sql},
                    updated_at = ?
                WHERE id = ?
                """,
                (status, published_at, error_message, now, record_id),
            )
            if cursor.rowcount == 0:
                raise RecordNotFoundError(f"Publishing record {record_id} not found.")

        row = self._fetchone("SELECT * FROM publishing_queue WHERE id = ?", (record_id,))
        assert row is not None
        return self._row_to_model(row)
