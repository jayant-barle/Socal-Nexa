"""Tests for all SQLite repositories and ConfigManager SQLite synchronization."""

from pathlib import Path

import pytest

from app.core.config_manager import ConfigManager
from app.database.exceptions import DatabaseError, RecordNotFoundError, ValidationError
from app.database.manager import DatabaseManager
from app.database.repositories import (
    AccountRepository,
    ActivityRepository,
    AIProviderRepository,
    ContentRepository,
    MediaRepository,
    PublishingRepository,
    ScheduleRepository,
    SettingsRepository,
    TrendRepository,
)
from app.utils.paths import resolve_paths


def test_settings_repository_types_and_secret_rejection(tmp_path: Path) -> None:
    manager = DatabaseManager(tmp_path / "test.db")
    manager.initialize()
    try:
        repo = SettingsRepository(manager.connection)
        repo.set_setting("ui_theme", "dark")
        repo.set_setting("daily_limit", 5)
        repo.set_setting("min_score", 0.75)
        repo.set_setting("auto_enabled", True)

        assert repo.get_value("ui_theme") == "dark"
        assert repo.get_value("daily_limit") == 5
        assert repo.get_value("min_score") == 0.75
        assert repo.get_value("auto_enabled") is True
        assert repo.get_value("missing", "fallback") == "fallback"

        with pytest.raises(ValidationError):
            repo.set_setting("fb_access_token", "secret")

        assert repo.delete_setting("ui_theme") is True
        assert repo.get_record("ui_theme") is None
    finally:
        manager.close()


def test_config_manager_syncs_with_settings_repository(tmp_path: Path) -> None:
    paths = resolve_paths(root_dir=tmp_path, ensure_dirs=True)
    db = DatabaseManager(paths.data_dir / "social_nexa.db")
    db.initialize()
    try:
        repo = SettingsRepository(db.connection)
        cfg = ConfigManager(paths=paths, settings_repo=repo)
        cfg.load()
        cfg.update({"theme": "dark", "automation_enabled": True})

        assert repo.get_value("theme") == "dark"
        assert repo.get_value("automation_enabled") is True

        rehydrated = ConfigManager(paths=paths, settings_repo=repo).load()
        assert rehydrated["theme"] == "dark"
        assert rehydrated["automation_enabled"] is True
    finally:
        db.close()


def test_domain_repositories_crud_and_constraints(tmp_path: Path) -> None:
    manager = DatabaseManager(tmp_path / "domain.db")
    manager.initialize()
    try:
        accounts = AccountRepository(manager.connection)
        acc = accounts.upsert_account(
            "page_123",
            "Tech Page",
            connection_status="disconnected",
            encrypted_credentials_reference="keyring://social-nexa/page_123",
        )
        assert acc.page_id == "page_123"
        assert len(accounts.list_accounts()) == 1

        trends = TrendRepository(manager.connection)
        trends.add_trend("AI Desktop Tools", "global", "google_trends", relevance_score=0.9)
        trends.add_trend("AI Desktop Tools", "global", "google_trends", relevance_score=0.95)
        trends.add_trend("India Tech Summit", "india", "news", relevance_score=0.8)
        assert len(trends.list_trends(region="global")) == 1
        assert trends.list_trends(region="global")[0].relevance_score == 0.95
        with pytest.raises(ValidationError):
            trends.add_trend("Invalid", "europe", "news")

        media_file_on_disk = tmp_path / "sample.jpg"
        media_file_on_disk.write_bytes(b"fake-image-bytes")
        media = MediaRepository(manager.connection)
        m_rec = media.add_media(
            str(media_file_on_disk),
            "sample.jpg",
            "image",
            file_size=16,
            file_hash="abc123",
        )
        assert media.get_by_hash("abc123") is not None
        assert media.delete_record(m_rec.id or 0) is True
        assert media_file_on_disk.exists()

        content = ContentRepository(manager.connection)
        post = content.create_post("trend", caption="Hello", hashtags="#AI")
        assert content.update_status(post.id or 0, "ready").content_status == "ready"
        with pytest.raises(RecordNotFoundError):
            content.get_post(99999)

        publishing = PublishingRepository(manager.connection)
        queued = publishing.enqueue(post.id or 0, facebook_account_id=acc.id, status="pending")
        updated_q = publishing.update_status(
            queued.id or 0, "published", published_at="2026-12-11T12:00:00Z", increment_attempt=True
        )
        assert updated_q.attempt_count == 1
        assert updated_q.status == "published"

        schedules = ScheduleRepository(manager.connection)
        sched = schedules.save_schedule(
            "default", daily_limit=4, preferred_times='["09:00"]', is_active=True
        )
        assert sched.is_active is True
        assert len(schedules.list_schedules(active_only=True)) == 1

        providers = AIProviderRepository(manager.connection)
        prov = providers.upsert_provider(
            "ollama_local",
            "local",
            "llama3.2",
            endpoint_url="http://localhost:11434",
            is_enabled=True,
        )
        assert prov.is_enabled is True
        assert len(providers.list_providers(enabled_only=True)) == 1

        activity = ActivityRepository(manager.connection)
        activity.record("info", "database", "Stage 03 verified")
        assert len(activity.list_recent(level="INFO")) == 1
    finally:
        manager.close()


def test_publishing_history_creation_retrieval_nullable_and_invalid_refs(tmp_path: Path) -> None:
    manager = DatabaseManager(tmp_path / "history.db")
    manager.initialize()
    try:
        content = ContentRepository(manager.connection)
        post = content.create_post("manual", caption="History test")
        publishing = PublishingRepository(manager.connection)
        queued = publishing.enqueue(post.id or 0, status="publishing")

        # Nullable queue/external_post_id/error_details/completed_at
        h1 = publishing.record_history(post.id or 0, 1, "failed", error_details="timeout")
        assert h1.publishing_queue_id is None
        assert h1.external_post_id is None
        assert h1.completed_at is None
        assert h1.error_details == "timeout"

        h2 = publishing.record_history(
            post.id or 0,
            2,
            "published",
            publishing_queue_id=queued.id,
            external_post_id="fb_post_987",
            completed_at="2026-12-11T12:05:00Z",
        )
        fetched = publishing.get_history_entry(h2.id or 0)
        assert fetched.external_post_id == "fb_post_987"
        assert fetched.publishing_queue_id == queued.id

        assert len(publishing.list_history(content_post_id=post.id)) == 2
        assert len(publishing.list_history(publishing_queue_id=queued.id)) == 1
        assert len(publishing.list_history(attempt_status="failed")) == 1

        with pytest.raises(ValidationError):
            publishing.record_history(post.id or 0, 0, "failed")

        with pytest.raises(DatabaseError):
            publishing.record_history(99999, 1, "failed")

        with pytest.raises(RecordNotFoundError):
            publishing.get_history_entry(99999)
    finally:
        manager.close()
