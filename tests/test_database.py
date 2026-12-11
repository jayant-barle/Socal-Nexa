"""Tests for SQLite connection, foreign keys, transactions, and migrations."""

import sqlite3
from pathlib import Path

import pytest

from app.database.exceptions import DatabaseError
from app.database.manager import DatabaseManager


def test_database_initialization_and_migrations(tmp_path: Path) -> None:
    db_path = tmp_path / "data" / "social_nexa.db"
    manager = DatabaseManager(db_path)
    manager.initialize()

    try:
        assert db_path.exists()
        assert manager.applied_migrations() == ["0001", "0002", "0003"]

        # Re-running initialize is idempotent.
        manager.initialize()
        assert manager.applied_migrations() == ["0001", "0002", "0003"]

        conn = manager.connection.connect()
        fk_enabled = conn.execute("PRAGMA foreign_keys;").fetchone()[0]
        assert fk_enabled == 1
        assert conn.execute("PRAGMA integrity_check;").fetchone()[0] == "ok"

        tables = {
            row["name"]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            ).fetchall()
        }
        expected_tables = {
            "schema_migrations",
            "settings",
            "facebook_accounts",
            "trend_topics",
            "media_files",
            "content_posts",
            "publishing_queue",
            "publishing_history",
            "schedules",
            "ai_providers",
            "activity_logs",
        }
        assert expected_tables.issubset(tables)
    finally:
        manager.close()


def test_transaction_rollback_on_error(tmp_path: Path) -> None:
    db_path = tmp_path / "social_nexa.db"
    manager = DatabaseManager(db_path)
    manager.initialize()

    try:
        with pytest.raises(DatabaseError):
            with manager.connection.transaction() as conn:
                conn.execute(
                    "INSERT INTO activity_logs (level, module, message, created_at) "
                    "VALUES (?, ?, ?, ?)",
                    ("INFO", "test", "should roll back", "2026-12-11T00:00:00Z"),
                )
                # Violate CHECK constraint on region to force rollback.
                conn.execute(
                    "INSERT INTO trend_topics (topic, region, source, discovered_at, created_at) "
                    "VALUES (?, ?, ?, ?, ?)",
                    ("bad", "mars", "unit", "2026-12-11T00:00:00Z", "2026-12-11T00:00:00Z"),
                )

        rows = manager.connection.connect().execute("SELECT * FROM activity_logs").fetchall()
        assert rows == []
    finally:
        manager.close()


def test_foreign_key_constraint_enforced(tmp_path: Path) -> None:
    db_path = tmp_path / "social_nexa.db"
    manager = DatabaseManager(db_path)
    manager.initialize()

    try:
        with pytest.raises(DatabaseError):
            with manager.connection.transaction() as conn:
                conn.execute(
                    "INSERT INTO publishing_queue "
                    "(content_post_id, status, created_at, updated_at) "
                    "VALUES (?, ?, ?, ?)",
                    (99999, "pending", "2026-12-11T00:00:00Z", "2026-12-11T00:00:00Z"),
                )
    finally:
        manager.close()
        assert isinstance(sqlite3.sqlite_version, str)
