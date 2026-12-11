"""Custom exceptions for database operations and migrations."""


class DatabaseError(Exception):
    """Base exception for all database failures."""


class MigrationError(DatabaseError):
    """Raised when applying a database migration fails."""


class ValidationError(DatabaseError):
    """Raised when input data violates model or repository constraints."""


class RecordNotFoundError(DatabaseError):
    """Raised when an expected database record does not exist."""
