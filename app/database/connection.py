"""SQLite connection and transaction management."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from app.database.exceptions import DatabaseError


class DatabaseConnection:
    """Manages a SQLite connection with foreign keys and safe transactions."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        self._conn: sqlite3.Connection | None = None

    def connect(self) -> sqlite3.Connection:
        """Open (or return) the SQLite connection with required PRAGMAs."""
        if self._conn is not None:
            return self._conn

        try:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.execute("PRAGMA journal_mode = WAL;")
            conn.execute("PRAGMA busy_timeout = 5000;")
            self._conn = conn
            return conn
        except sqlite3.Error as exc:
            raise DatabaseError(
                f"Failed to connect to SQLite database '{self.db_path}': {exc}"
            ) from exc

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        """Execute a block inside an explicit SQLite transaction."""
        conn = self.connect()
        try:
            yield conn
            conn.commit()
        except DatabaseError:
            conn.rollback()
            raise
        except sqlite3.Error as exc:
            conn.rollback()
            raise DatabaseError(f"Database transaction failed: {exc}") from exc
        except Exception:
            conn.rollback()
            raise

    def close(self) -> None:
        """Close the active SQLite connection if open."""
        if self._conn is not None:
            self._conn.close()
            self._conn = None
