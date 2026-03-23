from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


# ---------------------------------------------------------------------------
# Supplier
# ---------------------------------------------------------------------------

class SupplierCreate(BaseModel):
    name: str
    contact_email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    lead_time_days: int = 7
    rating: int = 5


class SupplierResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    contact_email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    lead_time_days: int
    rating: int
    created_at: datetime


# ---------------------------------------------------------------------------
# Product
# ---------------------------------------------------------------------------

class ProductCreate(BaseModel):
    sku: str
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    unit_price: Decimal
    cost_price: Optional[Decimal] = None
    unit_of_measure: str = "unit"
    min_stock_level: int = 0
    max_stock_level: int = 1000
    supplier_id: Optional[uuid.UUID] = None


class ProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    sku: str
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    unit_price: Decimal
    cost_price: Optional[Decimal] = None
    unit_of_measure: str
    min_stock_level: int
    max_stock_level: int
    supplier_id: Optional[uuid.UUID] = None
    created_at: datetime


# ---------------------------------------------------------------------------
# Warehouse
# ---------------------------------------------------------------------------

class WarehouseCreate(BaseModel):
    name: str
    location: Optional[str] = None


class WarehouseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    location: Optional[str] = None
    created_at: datetime


# ---------------------------------------------------------------------------
# Stock Level
# ---------------------------------------------------------------------------

class StockLevelResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    product_id: uuid.UUID
    warehouse_id: uuid.UUID
    quantity: Decimal
    created_at: datetime


# ---------------------------------------------------------------------------
# Purchase Order
# ---------------------------------------------------------------------------

class PurchaseOrderLineCreate(BaseModel):
    product_id: uuid.UUID
    quantity: Decimal
    unit_price: Decimal


class PurchaseOrderLineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    po_id: uuid.UUID
    product_id: uuid.UUID
    quantity: Decimal
    unit_price: Decimal
    total: Decimal


class PurchaseOrderCreate(BaseModel):
    supplier_id: uuid.UUID
    order_date: date
    expected_date: Optional[date] = None
    notes: Optional[str] = None
    lines: list[PurchaseOrderLineCreate] = []


class PurchaseOrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    supplier_id: uuid.UUID
    status: str
    order_date: date
    expected_date: Optional[date] = None
    total: Decimal
    notes: Optional[str] = None
    created_at: datetime
    lines: list[PurchaseOrderLineResponse] = []


# ---------------------------------------------------------------------------
# Stock Movement
# ---------------------------------------------------------------------------

class StockMovementCreate(BaseModel):
    product_id: uuid.UUID
    warehouse_id: uuid.UUID
    quantity: Decimal
    movement_type: str  # in/out/adjustment
    reference: Optional[str] = None
    notes: Optional[str] = None


class StockMovementResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    product_id: uuid.UUID
    warehouse_id: uuid.UUID
    quantity: Decimal
    movement_type: str
    reference: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
