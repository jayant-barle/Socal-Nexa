"""Database infrastructure package for Social Nexa."""

from app.database.connection import DatabaseConnection
from app.database.exceptions import (
    DatabaseError,
    MigrationError,
    RecordNotFoundError,
    ValidationError,
)
from app.database.manager import DatabaseManager

__all__ = [
    "DatabaseConnection",
    "DatabaseError",
    "DatabaseManager",
    "MigrationError",
    "RecordNotFoundError",
    "ValidationError",
]
