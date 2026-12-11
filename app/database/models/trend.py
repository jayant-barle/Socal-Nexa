"""Trend topic model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TrendTopic:
    """Discovered Global or Indian trend topic."""

    id: int | None
    topic: str
    region: str
    category: str
    source: str
    source_url: str | None
    relevance_score: float
    discovered_at: str
    status: str
    created_at: str
