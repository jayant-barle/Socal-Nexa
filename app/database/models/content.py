"""Content post model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ContentPost:
    """Draft or generated post record."""

    id: int | None
    source_type: str
    source_reference_id: int | None
    caption: str
    hashtags: str
    media_reference_id: int | None
    content_status: str
    created_at: str
    updated_at: str
