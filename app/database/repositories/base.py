"""Base repository with parameterized SQL helpers and transaction safety."""

import sqlite3
from datetime import UTC, datetime
from typing import Any

from app.database.connection import DatabaseConnection


class BaseRepository:
    """Shared database access helpers for all repositories."""

    def __init__(self, connection: DatabaseConnection) -> None:
        self._db = connection

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(UTC).isoformat()

    def _fetchone(self, query: str, params: tuple[Any, ...] = ()) -> sqlite3.Row | None:
        conn = self._db.connect()
        return conn.execute(query, params).fetchone()

    def _fetchall(self, query: str, params: tuple[Any, ...] = ()) -> list[sqlite3.Row]:
        conn = self._db.connect()
        return conn.execute(query, params).fetchall()
