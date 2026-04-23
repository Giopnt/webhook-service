from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class EventCreate(BaseModel):
    event_type: str
    payload: dict


class EventResponse(BaseModel):
    id: UUID
    event_type: str
    payload: dict
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
