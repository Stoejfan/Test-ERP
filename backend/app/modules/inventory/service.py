from __future__ import annotations

import uuid
from decimal import Decimal
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.inventory.models import (
    Product,
    PurchaseOrder,
    PurchaseOrderLine,
    StockLevel,
    StockMovement,
    Supplier,
    Warehouse,
)
from app.modules.inventory.schemas import (
    ProductCreate,
    PurchaseOrderCreate,
    StockMovementCreate,
    SupplierCreate,
    WarehouseCreate,
)


# ---------------------------------------------------------------------------
# Products
# ---------------------------------------------------------------------------

async def list_products(
    db: AsyncSession,
    category: Optional[str] = None,
    supplier_id: Optional[uuid.UUID] = None,
    skip: int = 0,
    limit: int = 50,
) -> list[Product]:
    stmt = select(Product)
    if category:
        stmt = stmt.where(Product.category == category)
    if supplier_id:
        stmt = stmt.where(Product.supplier_id == supplier_id)
    stmt = stmt.offset(skip).limit(limit).order_by(Product.name)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_product(db: AsyncSession, product_id: uuid.UUID) -> Optional[Product]:
    stmt = select(Product).where(Product.id == product_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_product(db: AsyncSession, data: ProductCreate) -> Product:
    product = Product(
        sku=data.sku,
        name=data.name,
        description=data.description,
        category=data.category,
        unit_price=data.unit_price,
        cost_price=data.cost_price,
        unit_of_measure=data.unit_of_measure,
        min_stock_level=data.min_stock_level,
        max_stock_level=data.max_stock_level,
        supplier_id=data.supplier_id,
    )
    db.add(product)
    await db.flush()
    await db.refresh(product)
    return product


# ---------------------------------------------------------------------------
# Stock Levels
# ---------------------------------------------------------------------------

async def get_stock_levels(
    db: AsyncSession,
    product_id: Optional[uuid.UUID] = None,
    warehouse_id: Optional[uuid.UUID] = None,
) -> list[StockLevel]:
    stmt = select(StockLevel).options(
        selectinload(StockLevel.product), selectinload(StockLevel.warehouse)
    )
    if product_id:
        stmt = stmt.where(StockLevel.product_id == product_id)
    if warehouse_id:
        stmt = stmt.where(StockLevel.warehouse_id == warehouse_id)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_low_stock_items(db: AsyncSession) -> list[dict]:
    """Return products where current stock is below min_stock_level."""
    stmt = (
        select(Product, StockLevel)
        .join(StockLevel, StockLevel.product_id == Product.id, isouter=True)
    )
    result = await db.execute(stmt)
    rows = result.all()

    low_stock = []
    seen: set = set()
    for product, stock in rows:
        if product.id in seen:
            continue
        seen.add(product.id)
        qty = float(stock.quantity) if stock else 0.0
        if qty <= product.min_stock_level:
            low_stock.append({
                "product_id": str(product.id),
                "sku": product.sku,
                "name": product.name,
                "current_stock": qty,
                "min_stock_level": product.min_stock_level,
            })
    return low_stock


# ---------------------------------------------------------------------------
# Purchase Orders
# ---------------------------------------------------------------------------

async def create_purchase_order(
    db: AsyncSession, data: PurchaseOrderCreate
) -> PurchaseOrder:
    total = Decimal("0")
    lines = []
    for line_data in data.lines:
        line_total = line_data.quantity * line_data.unit_price
        total += line_total
        lines.append(PurchaseOrderLine(
            product_id=line_data.product_id,
            quantity=line_data.quantity,
            unit_price=line_data.unit_price,
            total=line_total,
        ))

    po = PurchaseOrder(
        supplier_id=data.supplier_id,
        order_date=data.order_date,
        expected_date=data.expected_date,
        notes=data.notes,
        total=total,
        lines=lines,
    )
    db.add(po)
    await db.flush()
    await db.refresh(po)
    return po


async def list_purchase_orders(
    db: AsyncSession,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
) -> list[PurchaseOrder]:
    stmt = (
        select(PurchaseOrder)
        .options(selectinload(PurchaseOrder.lines))
    )
    if status:
        stmt = stmt.where(PurchaseOrder.status == status)
    stmt = stmt.offset(skip).limit(limit).order_by(PurchaseOrder.order_date.desc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def receive_purchase_order(
    db: AsyncSession, po_id: uuid.UUID, warehouse_id: uuid.UUID
) -> Optional[PurchaseOrder]:
    """Mark a PO as received and update stock levels accordingly."""
    stmt = (
        select(PurchaseOrder)
        .where(PurchaseOrder.id == po_id)
        .options(selectinload(PurchaseOrder.lines))
    )
    result = await db.execute(stmt)
    po = result.scalar_one_or_none()
    if po is None:
        return None

    po.status = "received"

    for line in po.lines:
        # Upsert stock level
        stock_stmt = select(StockLevel).where(
            StockLevel.product_id == line.product_id,
            StockLevel.warehouse_id == warehouse_id,
        )
        stock_result = await db.execute(stock_stmt)
        stock = stock_result.scalar_one_or_none()
        if stock:
            stock.quantity = Decimal(str(stock.quantity)) + Decimal(str(line.quantity))
        else:
            stock = StockLevel(
                product_id=line.product_id,
                warehouse_id=warehouse_id,
                quantity=line.quantity,
            )
            db.add(stock)

        # Record movement
        movement = StockMovement(
            product_id=line.product_id,
            warehouse_id=warehouse_id,
            quantity=line.quantity,
            movement_type="in",
            reference=str(po_id),
            notes=f"Received from PO {po_id}",
        )
        db.add(movement)

    await db.flush()
    await db.refresh(po)
    return po


# ---------------------------------------------------------------------------
# Suppliers / Warehouses
# ---------------------------------------------------------------------------

async def list_suppliers(db: AsyncSession) -> list[Supplier]:
    stmt = select(Supplier).order_by(Supplier.name)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def create_supplier(db: AsyncSession, data: SupplierCreate) -> Supplier:
    supplier = Supplier(
        name=data.name,
        contact_email=data.contact_email,
        phone=data.phone,
        address=data.address,
        lead_time_days=data.lead_time_days,
        rating=data.rating,
    )
    db.add(supplier)
    await db.flush()
    await db.refresh(supplier)
    return supplier


async def list_warehouses(db: AsyncSession) -> list[Warehouse]:
    stmt = select(Warehouse).order_by(Warehouse.name)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def create_warehouse(db: AsyncSession, data: WarehouseCreate) -> Warehouse:
    warehouse = Warehouse(name=data.name, location=data.location)
    db.add(warehouse)
    await db.flush()
    await db.refresh(warehouse)
    return warehouse


# ---------------------------------------------------------------------------
# Stock Movements
# ---------------------------------------------------------------------------

async def create_stock_movement(
    db: AsyncSession, data: StockMovementCreate
) -> StockMovement:
    movement = StockMovement(
        product_id=data.product_id,
        warehouse_id=data.warehouse_id,
        quantity=data.quantity,
        movement_type=data.movement_type,
        reference=data.reference,
        notes=data.notes,
    )
    db.add(movement)

    # Update stock level
    stock_stmt = select(StockLevel).where(
        StockLevel.product_id == data.product_id,
        StockLevel.warehouse_id == data.warehouse_id,
    )
    stock_result = await db.execute(stock_stmt)
    stock = stock_result.scalar_one_or_none()
    qty = Decimal(str(data.quantity))

    if stock:
        current = Decimal(str(stock.quantity))
        if data.movement_type == "in":
            stock.quantity = current + qty
        elif data.movement_type == "out":
            stock.quantity = current - qty
        else:  # adjustment
            stock.quantity = qty
    else:
        stock = StockLevel(
            product_id=data.product_id,
            warehouse_id=data.warehouse_id,
            quantity=qty if data.movement_type != "out" else Decimal("0"),
        )
        db.add(stock)

    await db.flush()
    await db.refresh(movement)
    return movement
