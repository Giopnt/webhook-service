import secrets
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, field_validator


class EndpointCreate(BaseModel):
    url: str
    description: str | None = None
    event_types: list[str] = []  # empty = receive all event types

    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        if not v.startswith(("http://", "https://")):
            raise ValueError("URL must start with http:// or https://")
        return v

    @field_validator("event_types")
    @classmethod
    def normalise_event_types(cls, v: list[str]) -> list[str]:
        return [t.strip().lower() for t in v if t.strip()]


class EndpointResponse(BaseModel):
    id: UUID
    url: str
    description: str | None
    event_types: list[str]
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class EndpointCreatedResponse(EndpointResponse):
    """Returned only on POST /endpoints — the secret is shown exactly once."""
    secret: str


def generate_secret() -> str:
    return secrets.token_hex(32)
