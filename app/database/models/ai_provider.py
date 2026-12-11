"""AI provider configuration model."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AIProviderConfig:
    """Local or cloud AI provider configuration (references only, no plaintext secrets)."""

    id: int | None
    provider_name: str
    provider_type: str
    model_name: str
    endpoint_url: str | None
    is_enabled: bool
    is_default: bool
    credentials_reference: str | None
    created_at: str
    updated_at: str
