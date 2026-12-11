"""Repository for publishing queue and history records."""

from app.database.exceptions import RecordNotFoundError, ValidationError
from app.database.models.publishing import PublishingHistoryRecord, PublishingRecord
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

    @staticmethod
    def _history_row_to_model(row) -> PublishingHistoryRecord:
        return PublishingHistoryRecord(
            id=row["id"],
            content_post_id=row["content_post_id"],
            publishing_queue_id=row["publishing_queue_id"],
            attempt_number=row["attempt_number"],
            attempt_status=row["attempt_status"],
            external_post_id=row["external_post_id"],
            error_details=row["error_details"],
            started_at=row["started_at"],
            completed_at=row["completed_at"],
            created_at=row["created_at"],
        )

    def record_history(
        self,
        content_post_id: int,
        attempt_number: int,
        attempt_status: str,
        *,
        publishing_queue_id: int | None = None,
        external_post_id: str | None = None,
        error_details: str | None = None,
        started_at: str | None = None,
        completed_at: str | None = None,
    ) -> PublishingHistoryRecord:
        """Create a publishing attempt history record."""
        if attempt_number < 1:
            raise ValidationError("attempt_number must be at least 1.")
        if not attempt_status.strip():
            raise ValidationError("attempt_status must be non-empty.")

        now = self._now_iso()
        start_ts = started_at or now
        with self._db.transaction() as conn:
            cursor = conn.execute(
                """
                INSERT INTO publishing_history (
                    content_post_id, publishing_queue_id, attempt_number,
                    attempt_status, external_post_id, error_details,
                    started_at, completed_at, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    content_post_id,
                    publishing_queue_id,
                    attempt_number,
                    attempt_status.strip(),
                    external_post_id,
                    error_details,
                    start_ts,
                    completed_at,
                    now,
                ),
            )
            history_id = cursor.lastrowid

        assert history_id is not None
        return self.get_history_entry(history_id)

    def get_history_entry(self, history_id: int) -> PublishingHistoryRecord:
        """Fetch a publishing history record by ID or raise RecordNotFoundError."""
        row = self._fetchone("SELECT * FROM publishing_history WHERE id = ?", (history_id,))
        if row is None:
            raise RecordNotFoundError(f"Publishing history record {history_id} not found.")
        return self._history_row_to_model(row)

    def list_history(
        self,
        *,
        content_post_id: int | None = None,
        publishing_queue_id: int | None = None,
        attempt_status: str | None = None,
    ) -> list[PublishingHistoryRecord]:
        """List publishing history records with optional filters."""
        clauses: list[str] = []
        params: list[int | str] = []
        if content_post_id is not None:
            clauses.append("content_post_id = ?")
            params.append(content_post_id)
        if publishing_queue_id is not None:
            clauses.append("publishing_queue_id = ?")
            params.append(publishing_queue_id)
        if attempt_status is not None:
            clauses.append("attempt_status = ?")
            params.append(attempt_status.strip())

        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self._fetchall(
            f"SELECT * FROM publishing_history {where} ORDER BY id DESC",
            tuple(params),
        )
        return [self._history_row_to_model(row) for row in rows]
