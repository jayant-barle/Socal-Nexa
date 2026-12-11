"""Facebook account model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class FacebookAccount:
    """Facebook Page metadata row (never stores plaintext tokens or passwords)."""

    id: int | None
    page_id: str
    page_name: str
    connection_status: str
    encrypted_credentials_reference: str | None
    created_at: str
    updated_at: str
    account_id: str | None = None
    account_display_name: str | None = None
    page_url: str | None = None
    browser_profile_ref: str | None = None
    last_verified_at: str | None = None
