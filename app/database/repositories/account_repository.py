"""Repository for Facebook Page metadata (references only, no plaintext secrets)."""

from app.database.exceptions import ValidationError
from app.database.models.facebook_account import FacebookAccount
from app.database.repositories.base import BaseRepository


class AccountRepository(BaseRepository):
    """CRUD operations for facebook_accounts."""

    @staticmethod
    def _row_to_model(row) -> FacebookAccount:
        return FacebookAccount(
            id=row["id"],
            page_id=row["page_id"],
            page_name=row["page_name"],
            connection_status=row["connection_status"],
            encrypted_credentials_reference=row["encrypted_credentials_reference"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def upsert_account(
        self,
        page_id: str,
        page_name: str,
        *,
        connection_status: str = "disconnected",
        encrypted_credentials_reference: str | None = None,
    ) -> FacebookAccount:
        """Insert or update Facebook Page metadata."""
        if not page_id.strip() or not page_name.strip():
            raise ValidationError("page_id and page_name must be non-empty.")

        now = self._now_iso()
        with self._db.transaction() as conn:
            conn.execute(
                """
                INSERT INTO facebook_accounts (
                    page_id, page_name, connection_status,
                    encrypted_credentials_reference, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(page_id) DO UPDATE SET
                    page_name = excluded.page_name,
                    connection_status = excluded.connection_status,
                    encrypted_credentials_reference = excluded.encrypted_credentials_reference,
                    updated_at = excluded.updated_at
                """,
                (
                    page_id.strip(),
                    page_name.strip(),
                    connection_status,
                    encrypted_credentials_reference,
                    now,
                    now,
                ),
            )

        account = self.get_by_page_id(page_id.strip())
        assert account is not None
        return account

    def get_by_page_id(self, page_id: str) -> FacebookAccount | None:
        """Fetch a Facebook account by its unique Page ID."""
        row = self._fetchone("SELECT * FROM facebook_accounts WHERE page_id = ?", (page_id,))
        return self._row_to_model(row) if row is not None else None

    def list_accounts(self) -> list[FacebookAccount]:
        """List all stored Facebook Page accounts."""
        rows = self._fetchall("SELECT * FROM facebook_accounts ORDER BY id")
        return [self._row_to_model(row) for row in rows]

    def delete_account(self, page_id: str) -> bool:
        """Delete a Facebook Page record by page_id."""
        with self._db.transaction() as conn:
            cursor = conn.execute("DELETE FROM facebook_accounts WHERE page_id = ?", (page_id,))
            return cursor.rowcount > 0
