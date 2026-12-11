"""Repository for indexed image and video metadata (never deletes disk files)."""

from app.database.exceptions import ValidationError
from app.database.models.media import MediaFile
from app.database.repositories.base import BaseRepository

VALID_MEDIA_TYPES = ("image", "video")


class MediaRepository(BaseRepository):
    """CRUD operations for media_files."""

    @staticmethod
    def _row_to_model(row) -> MediaFile:
        return MediaFile(
            id=row["id"],
            file_path=row["file_path"],
            file_name=row["file_name"],
            media_type=row["media_type"],
            file_size=row["file_size"],
            file_hash=row["file_hash"],
            mime_type=row["mime_type"],
            width=row["width"],
            height=row["height"],
            duration=row["duration"],
            processing_status=row["processing_status"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def add_media(
        self,
        file_path: str,
        file_name: str,
        media_type: str,
        *,
        file_size: int | None = None,
        file_hash: str | None = None,
        mime_type: str | None = None,
        width: int | None = None,
        height: int | None = None,
        duration: float | None = None,
        processing_status: str = "pending",
    ) -> MediaFile:
        """Register a media file record in the database."""
        norm_type = media_type.strip().lower()
        if norm_type not in VALID_MEDIA_TYPES:
            raise ValidationError(
                f"Invalid media_type '{media_type}'; expected 'image' or 'video'."
            )
        if not file_path.strip() or not file_name.strip():
            raise ValidationError("file_path and file_name must be non-empty.")

        now = self._now_iso()
        with self._db.transaction() as conn:
            cursor = conn.execute(
                """
                INSERT INTO media_files (
                    file_path, file_name, media_type, file_size, file_hash,
                    mime_type, width, height, duration, processing_status,
                    created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    file_path.strip(),
                    file_name.strip(),
                    norm_type,
                    file_size,
                    file_hash,
                    mime_type,
                    width,
                    height,
                    duration,
                    processing_status,
                    now,
                    now,
                ),
            )
            media_id = cursor.lastrowid

        row = self._fetchone("SELECT * FROM media_files WHERE id = ?", (media_id,))
        assert row is not None
        return self._row_to_model(row)

    def get_by_hash(self, file_hash: str) -> MediaFile | None:
        """Fetch a media record by its unique file hash."""
        row = self._fetchone("SELECT * FROM media_files WHERE file_hash = ?", (file_hash,))
        return self._row_to_model(row) if row is not None else None

    def list_media(
        self,
        *,
        media_type: str | None = None,
        processing_status: str | None = None,
    ) -> list[MediaFile]:
        """List media records with optional type/status filters."""
        clauses: list[str] = []
        params: list[str] = []
        if media_type is not None:
            clauses.append("media_type = ?")
            params.append(media_type.strip().lower())
        if processing_status is not None:
            clauses.append("processing_status = ?")
            params.append(processing_status)

        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self._fetchall(f"SELECT * FROM media_files {where} ORDER BY id DESC", tuple(params))
        return [self._row_to_model(row) for row in rows]

    def delete_record(self, media_id: int) -> bool:
        """Delete only the database row; original disk files are never modified."""
        with self._db.transaction() as conn:
            cursor = conn.execute("DELETE FROM media_files WHERE id = ?", (media_id,))
            return cursor.rowcount > 0
