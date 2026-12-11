"""Typed dataclass models for SQLite records."""

from app.database.models.activity import ActivityLogEntry
from app.database.models.ai_provider import AIProviderConfig
from app.database.models.content import ContentPost
from app.database.models.facebook_account import FacebookAccount
from app.database.models.media import MediaFile
from app.database.models.publishing import PublishingHistoryRecord, PublishingRecord
from app.database.models.schedule import ScheduleConfig
from app.database.models.settings import SettingRecord
from app.database.models.trend import TrendTopic

__all__ = [
    "AIProviderConfig",
    "ActivityLogEntry",
    "ContentPost",
    "FacebookAccount",
    "MediaFile",
    "PublishingHistoryRecord",
    "PublishingRecord",
    "ScheduleConfig",
    "SettingRecord",
    "TrendTopic",
]
