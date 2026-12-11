"""Repository for Global and Indian trend topics."""

from app.database.exceptions import ValidationError
from app.database.models.trend import TrendTopic
from app.database.repositories.base import BaseRepository

VALID_REGIONS = ("global", "india")


class TrendRepository(BaseRepository):
    """CRUD operations for trend_topics with region validation and deduplication."""

    @staticmethod
    def _row_to_model(row) -> TrendTopic:
        return TrendTopic(
            id=row["id"],
            topic=row["topic"],
            region=row["region"],
            category=row["category"],
            source=row["source"],
            source_url=row["source_url"],
            relevance_score=row["relevance_score"],
            discovered_at=row["discovered_at"],
            status=row["status"],
            created_at=row["created_at"],
        )

    def add_trend(
        self,
        topic: str,
        region: str,
        source: str,
        *,
        category: str = "general",
        source_url: str | None = None,
        relevance_score: float = 0.0,
        discovered_at: str | None = None,
        status: str = "new",
    ) -> TrendTopic:
        """Insert a trend topic or update relevance/status if (topic, region) already exists."""
        norm_region = region.strip().lower()
        if norm_region not in VALID_REGIONS:
            raise ValidationError(f"Invalid trend region '{region}'; expected 'global' or 'india'.")
        if not topic.strip() or not source.strip():
            raise ValidationError("topic and source must be non-empty.")

        now = self._now_iso()
        disc = discovered_at or now

        with self._db.transaction() as conn:
            conn.execute(
                """
                INSERT INTO trend_topics (
                    topic, region, category, source, source_url,
                    relevance_score, discovered_at, status, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(topic, region) DO UPDATE SET
                    relevance_score = excluded.relevance_score,
                    status = excluded.status,
                    source_url = COALESCE(excluded.source_url, trend_topics.source_url)
                """,
                (
                    topic.strip(),
                    norm_region,
                    category.strip(),
                    source.strip(),
                    source_url,
                    float(relevance_score),
                    disc,
                    status,
                    now,
                ),
            )

        row = self._fetchone(
            "SELECT * FROM trend_topics WHERE topic = ? AND region = ?",
            (topic.strip(), norm_region),
        )
        assert row is not None
        return self._row_to_model(row)

    def list_trends(
        self,
        *,
        region: str | None = None,
        status: str | None = None,
    ) -> list[TrendTopic]:
        """List trends optionally filtered by region and/or status."""
        clauses: list[str] = []
        params: list[str] = []
        if region is not None:
            clauses.append("region = ?")
            params.append(region.strip().lower())
        if status is not None:
            clauses.append("status = ?")
            params.append(status)

        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        rows = self._fetchall(
            f"SELECT * FROM trend_topics {where} ORDER BY relevance_score DESC, id DESC",
            tuple(params),
        )
        return [self._row_to_model(row) for row in rows]
