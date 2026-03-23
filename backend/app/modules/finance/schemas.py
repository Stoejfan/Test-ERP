from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


# ---------------------------------------------------------------------------
# Account
# ---------------------------------------------------------------------------

class AccountCreate(BaseModel):
    code: str
    name: str
    type: str  # asset/liability/equity/revenue/expense
    parent_id: Optional[uuid.UUID] = None
    is_active: bool = True


class AccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    code: str
    name: str
    type: str
    parent_id: Optional[uuid.UUID] = None
    is_active: bool
    created_at: datetime


# ---------------------------------------------------------------------------
# Journal Entry
# ---------------------------------------------------------------------------

class JournalLineCreate(BaseModel):
    account_id: uuid.UUID
    debit: Decimal = Decimal("0")
    credit: Decimal = Decimal("0")
    description: Optional[str] = None


class JournalLineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    entry_id: uuid.UUID
    account_id: uuid.UUID
    debit: Decimal
    credit: Decimal
    description: Optional[str] = None


class JournalEntryCreate(BaseModel):
    date: date
    description: str
    reference: Optional[str] = None
    lines: list[JournalLineCreate]


class JournalEntryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    date: date
    description: str
    status: str
    reference: Optional[str] = None
    created_at: datetime
    lines: list[JournalLineResponse] = []


# ---------------------------------------------------------------------------
# Invoice
# ---------------------------------------------------------------------------

class InvoiceLineCreate(BaseModel):
    description: str
    quantity: Decimal
    unit_price: Decimal
    tax_rate: Decimal = Decimal("0")


class InvoiceLineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    invoice_id: uuid.UUID
    description: str
    quantity: Decimal
    unit_price: Decimal
    tax_rate: Decimal
    amount: Decimal


class InvoiceCreate(BaseModel):
    number: str
    type: str  # payable/receivable
    contact_name: str
    contact_email: Optional[str] = None
    date: date
    due_date: Optional[date] = None
    currency: str = "USD"
    notes: Optional[str] = None
    lines: list[InvoiceLineCreate] = []


class InvoiceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    number: str
    type: str
    contact_name: str
    contact_email: Optional[str] = None
    date: date
    due_date: Optional[date] = None
    status: str
    subtotal: Decimal
    tax: Decimal
    total: Decimal
    currency: str
    notes: Optional[str] = None
    created_at: datetime
    lines: list[InvoiceLineResponse] = []


class InvoiceStatusUpdate(BaseModel):
    status: str


# ---------------------------------------------------------------------------
# Payment
# ---------------------------------------------------------------------------

class PaymentCreate(BaseModel):
    invoice_id: uuid.UUID
    amount: Decimal
    date: date
    method: str
    reference: Optional[str] = None


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    invoice_id: uuid.UUID
    amount: Decimal
    date: date
    method: str
    reference: Optional[str] = None
    created_at: datetime


# ---------------------------------------------------------------------------
# Budget
# ---------------------------------------------------------------------------

class BudgetCreate(BaseModel):
    name: str
    period_start: date
    period_end: date


class BudgetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    period_start: date
    period_end: date
    status: str
    created_at: datetime
