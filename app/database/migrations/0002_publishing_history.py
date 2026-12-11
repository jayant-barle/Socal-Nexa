"""Sequential migration adding the publishing_history table."""

import sqlite3

VERSION = "0002"
NAME = "publishing_history"


def upgrade(conn: sqlite3.Connection) -> None:
    """Create the publishing_history table and indexes."""
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS publishing_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content_post_id INTEGER NOT NULL,
            publishing_queue_id INTEGER,
            attempt_number INTEGER NOT NULL CHECK (attempt_number >= 1),
            attempt_status TEXT NOT NULL,
            external_post_id TEXT,
            error_details TEXT,
            started_at TEXT NOT NULL,
            completed_at TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (content_post_id) REFERENCES content_posts(id) ON DELETE CASCADE,
            FOREIGN KEY (publishing_queue_id) REFERENCES publishing_queue(id) ON DELETE SET NULL
        );

        CREATE INDEX IF NOT EXISTS idx_publishing_history_post_attempt
            ON publishing_history (content_post_id, attempt_number);

        CREATE INDEX IF NOT EXISTS idx_publishing_history_queue_status
            ON publishing_history (publishing_queue_id, attempt_status);
        """
    )
