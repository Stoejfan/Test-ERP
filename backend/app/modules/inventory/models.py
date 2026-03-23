from __future__ import annotations

import uuid

from sqlalchemy import Date, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.core.auth.models import TimestampMixin


class Supplier(TimestampMixin, Base):
    __tablename__ = "suppliers"

    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    contact_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    address: Mapped[str | None] = mapped_column(Text, nullable=True)
    lead_time_days: Mapped[int] = mapped_column(Integer, default=7, nullable=False)
    rating: Mapped[int] = mapped_column(Integer, default=5, nullable=False)

    products: Mapped[list[Product]] = relationship("Product", back_populates="supplier")
    purchase_orders: Mapped[list[PurchaseOrder]] = relationship("PurchaseOrder", back_populates="supplier")


class Product(TimestampMixin, Base):
    __tablename__ = "products"

    sku: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    unit_price: Mapped[object] = mapped_column(Numeric(15, 2), nullable=False)
    cost_price: Mapped[object | None] = mapped_column(Numeric(15, 2), nullable=True)
    unit_of_measure: Mapped[str] = mapped_column(String(50), default="unit", nullable=False)
    min_stock_level: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    max_stock_level: Mapped[int] = mapped_column(Integer, default=1000, nullable=False)
    supplier_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("suppliers.id", ondelete="SET NULL"), nullable=True
    )

    supplier: Mapped[Supplier | None] = relationship("Supplier", back_populates="products")
    stock_levels: Mapped[list[StockLevel]] = relationship("StockLevel", back_populates="product")
    purchase_order_lines: Mapped[list[PurchaseOrderLine]] = relationship(
        "PurchaseOrderLine", back_populates="product"
    )
    stock_movements: Mapped[list[StockMovement]] = relationship("StockMovement", back_populates="product")


class Warehouse(TimestampMixin, Base):
    __tablename__ = "warehouses"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)

    stock_levels: Mapped[list[StockLevel]] = relationship("StockLevel", back_populates="warehouse")
    stock_movements: Mapped[list[StockMovement]] = relationship("StockMovement", back_populates="warehouse")


class StockLevel(TimestampMixin, Base):
    __tablename__ = "stock_levels"
    __table_args__ = (
        UniqueConstraint("product_id", "warehouse_id", name="uq_stock_product_warehouse"),
    )

    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id", ondelete="CASCADE"), nullable=False
    )
    warehouse_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("warehouses.id", ondelete="CASCADE"), nullable=False
    )
    quantity: Mapped[object] = mapped_column(Numeric(10, 2), default=0, nullable=False)

    product: Mapped[Product] = relationship("Product", back_populates="stock_levels")
    warehouse: Mapped[Warehouse] = relationship("Warehouse", back_populates="stock_levels")


class PurchaseOrder(TimestampMixin, Base):
    __tablename__ = "purchase_orders"

    supplier_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("suppliers.id"), nullable=False
    )
    status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
    # draft/sent/confirmed/received/cancelled
    order_date: Mapped[object] = mapped_column(Date, nullable=False)
    expected_date: Mapped[object | None] = mapped_column(Date, nullable=True)
    total: Mapped[object] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    supplier: Mapped[Supplier] = relationship("Supplier", back_populates="purchase_orders")
    lines: Mapped[list[PurchaseOrderLine]] = relationship(
        "PurchaseOrderLine", back_populates="purchase_order", cascade="all, delete-orphan"
    )


class PurchaseOrderLine(TimestampMixin, Base):
    __tablename__ = "purchase_order_lines"

    po_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("purchase_orders.id", ondelete="CASCADE"), nullable=False
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id"), nullable=False
    )
    quantity: Mapped[object] = mapped_column(Numeric(10, 2), nullable=False)
    unit_price: Mapped[object] = mapped_column(Numeric(15, 2), nullable=False)
    total: Mapped[object] = mapped_column(Numeric(15, 2), nullable=False)

    purchase_order: Mapped[PurchaseOrder] = relationship("PurchaseOrder", back_populates="lines")
    product: Mapped[Product] = relationship("Product", back_populates="purchase_order_lines")


class StockMovement(TimestampMixin, Base):
    __tablename__ = "stock_movements"

    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id"), nullable=False
    )
    warehouse_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("warehouses.id"), nullable=False
    )
    quantity: Mapped[object] = mapped_column(Numeric(10, 2), nullable=False)
    movement_type: Mapped[str] = mapped_column(String(20), nullable=False)
    # in/out/adjustment
    reference: Mapped[str | None] = mapped_column(String(100), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    product: Mapped[Product] = relationship("Product", back_populates="stock_movements")
    warehouse: Mapped[Warehouse] = relationship("Warehouse", back_populates="stock_movements")
