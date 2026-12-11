"""Publishing queue/history record model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PublishingRecord:
    """Publishing queue and execution history entry."""

    id: int | None
    content_post_id: int
    facebook_account_id: int | None
    status: str
    scheduled_for: str | None
    published_at: str | None
    error_message: str | None
    attempt_count: int
    created_at: str
    updated_at: str
