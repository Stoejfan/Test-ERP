from __future__ import annotations

import uuid
from decimal import Decimal
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.sales.models import Quote, QuoteLine, SalesOrder, SalesOrderLine
from app.modules.sales.schemas import QuoteCreate, SalesOrderCreate


# ---------------------------------------------------------------------------
# Quotes
# ---------------------------------------------------------------------------

async def list_quotes(
    db: AsyncSession,
    status: Optional[str] = None,
    contact_id: Optional[uuid.UUID] = None,
    skip: int = 0,
    limit: int = 50,
) -> list[Quote]:
    stmt = select(Quote).options(selectinload(Quote.lines))
    if status:
        stmt = stmt.where(Quote.status == status)
    if contact_id:
        stmt = stmt.where(Quote.contact_id == contact_id)
    stmt = stmt.offset(skip).limit(limit).order_by(Quote.created_at.desc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_quote(db: AsyncSession, quote_id: uuid.UUID) -> Optional[Quote]:
    stmt = (
        select(Quote)
        .where(Quote.id == quote_id)
        .options(selectinload(Quote.lines))
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_quote(db: AsyncSession, data: QuoteCreate) -> Quote:
    subtotal = Decimal("0")
    lines = []
    for line_data in data.lines:
        line_total = line_data.quantity * line_data.unit_price * (
            1 - line_data.discount_pct / Decimal("100")
        )
        subtotal += line_total
        lines.append(QuoteLine(
            product_id=line_data.product_id,
            description=line_data.description,
            quantity=line_data.quantity,
            unit_price=line_data.unit_price,
            discount_pct=line_data.discount_pct,
            total=line_total,
        ))

    total = subtotal * (1 - data.discount_pct / Decimal("100"))

    quote = Quote(
        number=data.number,
        contact_id=data.contact_id,
        valid_until=data.valid_until,
        subtotal=subtotal,
        discount_pct=data.discount_pct,
        total=total,
        notes=data.notes,
        lines=lines,
    )
    db.add(quote)
    await db.flush()
    await db.refresh(quote)
    return quote


async def update_quote_status(
    db: AsyncSession, quote_id: uuid.UUID, status: str
) -> Optional[Quote]:
    quote = await get_quote(db, quote_id)
    if quote is None:
        return None
    quote.status = status
    await db.flush()
    return quote


# ---------------------------------------------------------------------------
# Sales Orders
# ---------------------------------------------------------------------------

async def list_sales_orders(
    db: AsyncSession,
    status: Optional[str] = None,
    contact_id: Optional[uuid.UUID] = None,
    skip: int = 0,
    limit: int = 50,
) -> list[SalesOrder]:
    stmt = select(SalesOrder).options(selectinload(SalesOrder.lines))
    if status:
        stmt = stmt.where(SalesOrder.status == status)
    if contact_id:
        stmt = stmt.where(SalesOrder.contact_id == contact_id)
    stmt = stmt.offset(skip).limit(limit).order_by(SalesOrder.order_date.desc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_sales_order(db: AsyncSession, order_id: uuid.UUID) -> Optional[SalesOrder]:
    stmt = (
        select(SalesOrder)
        .where(SalesOrder.id == order_id)
        .options(selectinload(SalesOrder.lines))
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_sales_order(db: AsyncSession, data: SalesOrderCreate) -> SalesOrder:
    total = Decimal("0")
    lines = []
    for line_data in data.lines:
        line_total = line_data.quantity * line_data.unit_price
        total += line_total
        lines.append(SalesOrderLine(
            product_id=line_data.product_id,
            description=line_data.description,
            quantity=line_data.quantity,
            unit_price=line_data.unit_price,
            total=line_total,
        ))

    order = SalesOrder(
        quote_id=data.quote_id,
        contact_id=data.contact_id,
        order_date=data.order_date,
        notes=data.notes,
        total=total,
        lines=lines,
    )
    db.add(order)
    await db.flush()
    await db.refresh(order)
    return order


async def update_sales_order_status(
    db: AsyncSession, order_id: uuid.UUID, status: str
) -> Optional[SalesOrder]:
    order = await get_sales_order(db, order_id)
    if order is None:
        return None
    order.status = status
    await db.flush()
    return order
