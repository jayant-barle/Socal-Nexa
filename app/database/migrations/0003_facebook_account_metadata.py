"""Sequential migration adding Facebook account and Page selection metadata columns."""

import sqlite3

VERSION = "0003"
NAME = "facebook_account_metadata"


def upgrade(conn: sqlite3.Connection) -> None:
    """Add account display, Page URL, browser profile ref, and verification timestamp columns."""
    conn.executescript(
        """
        ALTER TABLE facebook_accounts ADD COLUMN account_id TEXT;
        ALTER TABLE facebook_accounts ADD COLUMN account_display_name TEXT;
        ALTER TABLE facebook_accounts ADD COLUMN page_url TEXT;
        ALTER TABLE facebook_accounts ADD COLUMN browser_profile_ref TEXT;
        ALTER TABLE facebook_accounts ADD COLUMN last_verified_at TEXT;
        """
    )
