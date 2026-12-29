import uuid
from datetime import datetime
from typing import Any

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field


class EndpointCreate(BaseModel):
    url: AnyHttpUrl
    event_types: list[str] = Field(default_factory=lambda: ["*"], min_length=1)


class EndpointOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    url: str
    secret: str
    event_types: list[str]
    active: bool
    created_at: datetime


class EventCreate(BaseModel):
    type: str = Field(min_length=1, max_length=200)
    payload: dict[str, Any]


class EventAccepted(BaseModel):
    event_id: uuid.UUID
    delivery_ids: list[uuid.UUID]


class AttemptOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    attempt_number: int
    status_code: int | None
    latency_ms: int
    error: str | None
    created_at: datetime


class DeliveryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    event_id: uuid.UUID
    endpoint_id: uuid.UUID
    status: str
    attempt_count: int
    max_attempts: int
    next_attempt_at: datetime | None
    created_at: datetime
    updated_at: datetime