from __future__ import annotations

import uuid

from sqlalchemy import Date, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.core.auth.models import TimestampMixin


class Quote(TimestampMixin, Base):
    __tablename__ = "quotes"

    number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    # FK to crm.contacts - no FK constraint for simplicity
    contact_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
    # draft/sent/accepted/rejected/expired
    valid_until: Mapped[object | None] = mapped_column(Date, nullable=True)
    subtotal: Mapped[object] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    discount_pct: Mapped[object] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    total: Mapped[object] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    lines: Mapped[list[QuoteLine]] = relationship(
        "QuoteLine", back_populates="quote", cascade="all, delete-orphan"
    )
    sales_orders: Mapped[list[SalesOrder]] = relationship("SalesOrder", back_populates="quote")


class QuoteLine(TimestampMixin, Base):
    __tablename__ = "quote_lines"

    quote_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("quotes.id", ondelete="CASCADE"), nullable=False
    )
    # FK to inventory.products - no FK constraint for simplicity
    product_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    quantity: Mapped[object] = mapped_column(Numeric(10, 2), nullable=False)
    unit_price: Mapped[object] = mapped_column(Numeric(15, 2), nullable=False)
    discount_pct: Mapped[object] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    total: Mapped[object] = mapped_column(Numeric(15, 2), nullable=False)

    quote: Mapped[Quote] = relationship("Quote", back_populates="lines")


class SalesOrder(TimestampMixin, Base):
    __tablename__ = "sales_orders"

    quote_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("quotes.id", ondelete="SET NULL"), nullable=True
    )
    # FK to crm.contacts - no FK constraint for simplicity
    contact_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="confirmed", nullable=False)
    # confirmed/processing/shipped/delivered/cancelled
    order_date: Mapped[object] = mapped_column(Date, nullable=False)
    total: Mapped[object] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    quote: Mapped[Quote | None] = relationship("Quote", back_populates="sales_orders")
    lines: Mapped[list[SalesOrderLine]] = relationship(
        "SalesOrderLine", back_populates="order", cascade="all, delete-orphan"
    )


class SalesOrderLine(TimestampMixin, Base):
    __tablename__ = "sales_order_lines"

    order_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("sales_orders.id", ondelete="CASCADE"), nullable=False
    )
    # FK to inventory.products - no FK constraint for simplicity
    product_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    quantity: Mapped[object] = mapped_column(Numeric(10, 2), nullable=False)
    unit_price: Mapped[object] = mapped_column(Numeric(15, 2), nullable=False)
    total: Mapped[object] = mapped_column(Numeric(15, 2), nullable=False)

    order: Mapped[SalesOrder] = relationship("SalesOrder", back_populates="lines")
