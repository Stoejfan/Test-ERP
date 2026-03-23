from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


# ---------------------------------------------------------------------------
# Contact
# ---------------------------------------------------------------------------

class ContactCreate(BaseModel):
    type: str = "person"
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    source: Optional[str] = None
    tags: Optional[str] = None
    notes: Optional[str] = None


class ContactResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    type: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    source: Optional[str] = None
    tags: Optional[str] = None
    owner_id: Optional[uuid.UUID] = None
    notes: Optional[str] = None
    created_at: datetime


# ---------------------------------------------------------------------------
# Deal
# ---------------------------------------------------------------------------

class DealCreate(BaseModel):
    name: str
    contact_id: Optional[uuid.UUID] = None
    stage: str = "lead"
    value: Optional[Decimal] = None
    probability: int = 0
    expected_close: Optional[date] = None
    notes: Optional[str] = None


class DealResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    contact_id: Optional[uuid.UUID] = None
    stage: str
    value: Optional[Decimal] = None
    probability: int
    expected_close: Optional[date] = None
    owner_id: Optional[uuid.UUID] = None
    notes: Optional[str] = None
    created_at: datetime


class DealStageUpdate(BaseModel):
    stage: str


# ---------------------------------------------------------------------------
# Activity
# ---------------------------------------------------------------------------

class ActivityCreate(BaseModel):
    contact_id: Optional[uuid.UUID] = None
    deal_id: Optional[uuid.UUID] = None
    type: str  # call/email/meeting/note
    description: str
    date: datetime


class ActivityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    contact_id: Optional[uuid.UUID] = None
    deal_id: Optional[uuid.UUID] = None
    type: str
    description: str
    date: datetime
    created_by: Optional[uuid.UUID] = None
    created_at: datetime
