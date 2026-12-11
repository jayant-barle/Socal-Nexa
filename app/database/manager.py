"""Database lifecycle and migration manager."""

import importlib
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from app.database.connection import DatabaseConnection
from app.database.exceptions import MigrationError
from app.logging.logger import get_logger

logger = get_logger("database")

_MIGRATIONS = [
    importlib.import_module("app.database.migrations.0001_initial_schema"),
    importlib.import_module("app.database.migrations.0002_publishing_history"),
    importlib.import_module("app.database.migrations.0003_facebook_account_metadata"),
]


class DatabaseManager:
    """Initializes SQLite storage, runs migrations, and manages connection lifecycle."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        self.connection = DatabaseConnection(self.db_path)

    def initialize(self) -> None:
        """Connect to SQLite and apply all pending schema migrations."""
        self.connection.connect()
        self._apply_migrations()
        logger.info("Database initialized at %s", self.db_path)

    def _apply_migrations(self) -> None:
        with self.connection.transaction() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS schema_migrations (
                    version TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    applied_at TEXT NOT NULL
                )
                """
            )
            rows = conn.execute("SELECT version FROM schema_migrations").fetchall()
            applied = {row["version"] for row in rows}

            for migration in _MIGRATIONS:
                if migration.VERSION in applied:
                    continue
                try:
                    migration.upgrade(conn)
                    conn.execute(
                        "INSERT INTO schema_migrations (version, name, applied_at) "
                        "VALUES (?, ?, ?)",
                        (migration.VERSION, migration.NAME, datetime.now(UTC).isoformat()),
                    )
                except sqlite3.Error as exc:
                    raise MigrationError(
                        f"Migration {migration.VERSION}_{migration.NAME} failed: {exc}"
                    ) from exc

    def applied_migrations(self) -> list[str]:
        """Return applied migration version identifiers in order."""
        conn = self.connection.connect()
        rows = conn.execute("SELECT version FROM schema_migrations ORDER BY version").fetchall()
        return [row["version"] for row in rows]

    def close(self) -> None:
        """Close the managed database connection."""
        self.connection.close()
