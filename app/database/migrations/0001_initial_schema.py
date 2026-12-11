"""Initial Stage 03 SQLite schema migration."""

import sqlite3

VERSION = "0001"
NAME = "initial_schema"


def upgrade(conn: sqlite3.Connection) -> None:
    """Create all initial Social Nexa tables and indexes."""
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key TEXT NOT NULL UNIQUE,
            value TEXT NOT NULL,
            value_type TEXT NOT NULL CHECK (value_type IN ('str', 'int', 'float', 'bool')),
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS facebook_accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            page_id TEXT NOT NULL UNIQUE,
            page_name TEXT NOT NULL,
            connection_status TEXT NOT NULL DEFAULT 'disconnected',
            encrypted_credentials_reference TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS trend_topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            region TEXT NOT NULL CHECK (region IN ('global', 'india')),
            category TEXT NOT NULL DEFAULT 'general',
            source TEXT NOT NULL,
            source_url TEXT,
            relevance_score REAL NOT NULL DEFAULT 0.0,
            discovered_at TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'new',
            created_at TEXT NOT NULL,
            UNIQUE (topic, region)
        );
        CREATE INDEX IF NOT EXISTS idx_trend_topics_region_status
            ON trend_topics (region, status);

        CREATE TABLE IF NOT EXISTS media_files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_path TEXT NOT NULL UNIQUE,
            file_name TEXT NOT NULL,
            media_type TEXT NOT NULL CHECK (media_type IN ('image', 'video')),
            file_size INTEGER,
            file_hash TEXT UNIQUE,
            mime_type TEXT,
            width INTEGER,
            height INTEGER,
            duration REAL,
            processing_status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_media_files_type_status
            ON media_files (media_type, processing_status);

        CREATE TABLE IF NOT EXISTS content_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_type TEXT NOT NULL CHECK (source_type IN ('trend', 'folder', 'manual')),
            source_reference_id INTEGER,
            caption TEXT NOT NULL DEFAULT '',
            hashtags TEXT NOT NULL DEFAULT '',
            media_reference_id INTEGER,
            content_status TEXT NOT NULL DEFAULT 'draft',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (media_reference_id) REFERENCES media_files(id) ON DELETE SET NULL
        );
        CREATE INDEX IF NOT EXISTS idx_content_posts_status_source
            ON content_posts (content_status, source_type);

        CREATE TABLE IF NOT EXISTS publishing_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content_post_id INTEGER NOT NULL,
            facebook_account_id INTEGER,
            status TEXT NOT NULL DEFAULT 'pending',
            scheduled_for TEXT,
            published_at TEXT,
            error_message TEXT,
            attempt_count INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (content_post_id) REFERENCES content_posts(id) ON DELETE CASCADE,
            FOREIGN KEY (facebook_account_id) REFERENCES facebook_accounts(id) ON DELETE SET NULL
        );
        CREATE INDEX IF NOT EXISTS idx_publishing_queue_status_scheduled
            ON publishing_queue (status, scheduled_for);

        CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            daily_limit INTEGER NOT NULL DEFAULT 3,
            preferred_times TEXT NOT NULL DEFAULT '[]',
            is_active INTEGER NOT NULL DEFAULT 0 CHECK (is_active IN (0, 1)),
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS ai_providers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            provider_name TEXT NOT NULL UNIQUE,
            provider_type TEXT NOT NULL CHECK (provider_type IN ('local', 'cloud')),
            model_name TEXT NOT NULL,
            endpoint_url TEXT,
            is_enabled INTEGER NOT NULL DEFAULT 0 CHECK (is_enabled IN (0, 1)),
            is_default INTEGER NOT NULL DEFAULT 0 CHECK (is_default IN (0, 1)),
            credentials_reference TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            level TEXT NOT NULL,
            module TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_activity_logs_level_created
            ON activity_logs (level, created_at);
        """
    )
