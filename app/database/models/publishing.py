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


@dataclass(frozen=True)
class PublishingHistoryRecord:
    """Individual publishing attempt history row."""

    id: int | None
    content_post_id: int
    publishing_queue_id: int | None
    attempt_number: int
    attempt_status: str
    external_post_id: str | None
    error_details: str | None
    started_at: str
    completed_at: str | None
    created_at: str
