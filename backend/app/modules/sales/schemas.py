from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


# ---------------------------------------------------------------------------
# Quote
# ---------------------------------------------------------------------------

class QuoteLineCreate(BaseModel):
    product_id: Optional[uuid.UUID] = None
    description: str
    quantity: Decimal
    unit_price: Decimal
    discount_pct: Decimal = Decimal("0")


class QuoteLineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    quote_id: uuid.UUID
    product_id: Optional[uuid.UUID] = None
    description: str
    quantity: Decimal
    unit_price: Decimal
    discount_pct: Decimal
    total: Decimal


class QuoteCreate(BaseModel):
    number: str
    contact_id: Optional[uuid.UUID] = None
    valid_until: Optional[date] = None
    discount_pct: Decimal = Decimal("0")
    notes: Optional[str] = None
    lines: list[QuoteLineCreate] = []


class QuoteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    number: str
    contact_id: Optional[uuid.UUID] = None
    status: str
    valid_until: Optional[date] = None
    subtotal: Decimal
    discount_pct: Decimal
    total: Decimal
    notes: Optional[str] = None
    created_at: datetime
    lines: list[QuoteLineResponse] = []


class QuoteStatusUpdate(BaseModel):
    status: str


# ---------------------------------------------------------------------------
# Sales Order
# ---------------------------------------------------------------------------

class SalesOrderLineCreate(BaseModel):
    product_id: Optional[uuid.UUID] = None
    description: str
    quantity: Decimal
    unit_price: Decimal


class SalesOrderLineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    order_id: uuid.UUID
    product_id: Optional[uuid.UUID] = None
    description: str
    quantity: Decimal
    unit_price: Decimal
    total: Decimal


class SalesOrderCreate(BaseModel):
    quote_id: Optional[uuid.UUID] = None
    contact_id: Optional[uuid.UUID] = None
    order_date: date
    notes: Optional[str] = None
    lines: list[SalesOrderLineCreate] = []


class SalesOrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    quote_id: Optional[uuid.UUID] = None
    contact_id: Optional[uuid.UUID] = None
    status: str
    order_date: date
    total: Decimal
    notes: Optional[str] = None
    created_at: datetime
    lines: list[SalesOrderLineResponse] = []


class SalesOrderStatusUpdate(BaseModel):
    status: str
