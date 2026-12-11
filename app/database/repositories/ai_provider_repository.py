"""Repository for AI provider configurations (references only, no plaintext keys)."""

from app.database.exceptions import ValidationError
from app.database.models.ai_provider import AIProviderConfig
from app.database.repositories.base import BaseRepository

VALID_PROVIDER_TYPES = ("local", "cloud")


class AIProviderRepository(BaseRepository):
    """CRUD operations for ai_providers."""

    @staticmethod
    def _row_to_model(row) -> AIProviderConfig:
        return AIProviderConfig(
            id=row["id"],
            provider_name=row["provider_name"],
            provider_type=row["provider_type"],
            model_name=row["model_name"],
            endpoint_url=row["endpoint_url"],
            is_enabled=bool(row["is_enabled"]),
            is_default=bool(row["is_default"]),
            credentials_reference=row["credentials_reference"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def upsert_provider(
        self,
        provider_name: str,
        provider_type: str,
        model_name: str,
        *,
        endpoint_url: str | None = None,
        is_enabled: bool = False,
        is_default: bool = False,
        credentials_reference: str | None = None,
    ) -> AIProviderConfig:
        """Insert or update an AI provider configuration."""
        norm_type = provider_type.strip().lower()
        if norm_type not in VALID_PROVIDER_TYPES:
            raise ValidationError(
                f"Invalid provider_type '{provider_type}'; expected 'local' or 'cloud'."
            )
        if not provider_name.strip() or not model_name.strip():
            raise ValidationError("provider_name and model_name must be non-empty.")

        now = self._now_iso()
        with self._db.transaction() as conn:
            conn.execute(
                """
                INSERT INTO ai_providers (
                    provider_name, provider_type, model_name, endpoint_url,
                    is_enabled, is_default, credentials_reference, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(provider_name) DO UPDATE SET
                    provider_type = excluded.provider_type,
                    model_name = excluded.model_name,
                    endpoint_url = excluded.endpoint_url,
                    is_enabled = excluded.is_enabled,
                    is_default = excluded.is_default,
                    credentials_reference = excluded.credentials_reference,
                    updated_at = excluded.updated_at
                """,
                (
                    provider_name.strip(),
                    norm_type,
                    model_name.strip(),
                    endpoint_url,
                    int(is_enabled),
                    int(is_default),
                    credentials_reference,
                    now,
                    now,
                ),
            )

        row = self._fetchone(
            "SELECT * FROM ai_providers WHERE provider_name = ?", (provider_name.strip(),)
        )
        assert row is not None
        return self._row_to_model(row)

    def list_providers(self, *, enabled_only: bool = False) -> list[AIProviderConfig]:
        """List configured AI providers."""
        query = (
            "SELECT * FROM ai_providers WHERE is_enabled = 1 ORDER BY id"
            if enabled_only
            else "SELECT * FROM ai_providers ORDER BY id"
        )
        return [self._row_to_model(row) for row in self._fetchall(query)]
