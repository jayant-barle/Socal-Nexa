"""Repository for draft and generated content posts."""

from app.database.exceptions import RecordNotFoundError, ValidationError
from app.database.models.content import ContentPost
from app.database.repositories.base import BaseRepository

VALID_SOURCE_TYPES = ("trend", "folder", "manual")


class ContentRepository(BaseRepository):
    """CRUD operations for content_posts."""

    @staticmethod
    def _row_to_model(row) -> ContentPost:
        return ContentPost(
            id=row["id"],
            source_type=row["source_type"],
            source_reference_id=row["source_reference_id"],
            caption=row["caption"],
            hashtags=row["hashtags"],
            media_reference_id=row["media_reference_id"],
            content_status=row["content_status"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def create_post(
        self,
        source_type: str,
        *,
        source_reference_id: int | None = None,
        caption: str = "",
        hashtags: str = "",
        media_reference_id: int | None = None,
        content_status: str = "draft",
    ) -> ContentPost:
        """Create a draft or generated content post."""
        norm_source = source_type.strip().lower()
        if norm_source not in VALID_SOURCE_TYPES:
            raise ValidationError(
                f"Invalid source_type '{source_type}'; expected 'trend', 'folder', or 'manual'."
            )

        now = self._now_iso()
        with self._db.transaction() as conn:
            cursor = conn.execute(
                """
                INSERT INTO content_posts (
                    source_type, source_reference_id, caption, hashtags,
                    media_reference_id, content_status, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    norm_source,
                    source_reference_id,
                    caption,
                    hashtags,
                    media_reference_id,
                    content_status,
                    now,
                    now,
                ),
            )
            post_id = cursor.lastrowid

        assert post_id is not None
        return self.get_post(post_id)

    def get_post(self, post_id: int) -> ContentPost:
        """Fetch a content post by ID or raise RecordNotFoundError."""
        row = self._fetchone("SELECT * FROM content_posts WHERE id = ?", (post_id,))
        if row is None:
            raise RecordNotFoundError(f"Content post {post_id} not found.")
        return self._row_to_model(row)

    def list_posts(
        self,
        *,
        content_status: str | None = None,
        source_type: str | None = None,
    ) -> list[ContentPost]:
        """List content posts with optional status and source filters."""
        clauses: list[str] = []
        params: list[str] = []
        if content_status is not None:
            clauses.append("content_status = ?")
            params.append(content_status)
        if source_type is not None:
            clauses.append("source_type = ?")
            params.append(source_type.strip().lower())

        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self._fetchall(
            f"SELECT * FROM content_posts {where} ORDER BY id DESC", tuple(params)
        )
        return [self._row_to_model(row) for row in rows]

    def update_status(self, post_id: int, content_status: str) -> ContentPost:
        """Update content_status for an existing post."""
        now = self._now_iso()
        with self._db.transaction() as conn:
            cursor = conn.execute(
                "UPDATE content_posts SET content_status = ?, updated_at = ? WHERE id = ?",
                (content_status, now, post_id),
            )
            if cursor.rowcount == 0:
                raise RecordNotFoundError(f"Content post {post_id} not found.")
        return self.get_post(post_id)
