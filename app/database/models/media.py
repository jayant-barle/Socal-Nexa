"""Media file model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MediaFile:
    """Indexed image or video metadata row."""

    id: int | None
    file_path: str
    file_name: str
    media_type: str
    file_size: int | None
    file_hash: str | None
    mime_type: str | None
    width: int | None
    height: int | None
    duration: float | None
    processing_status: str
    created_at: str
    updated_at: str
