from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.core.auth.dependencies import get_current_user
from app.core.auth.models import User
from app.modules.sales.schemas import (
    QuoteCreate,
    QuoteResponse,
    QuoteStatusUpdate,
    SalesOrderCreate,
    SalesOrderResponse,
    SalesOrderStatusUpdate,
)
from app.modules.sales import service

router = APIRouter(tags=["sales"])


# ---------------------------------------------------------------------------
# Quotes
# ---------------------------------------------------------------------------

@router.get("/quotes", response_model=list[QuoteResponse])
async def list_quotes(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
    quote_status: str | None = None,
    contact_id: uuid.UUID | None = None,
    skip: int = 0,
    limit: int = 50,
):
    return await service.list_quotes(db, status=quote_status, contact_id=contact_id, skip=skip, limit=limit)


@router.post("/quotes", response_model=QuoteResponse, status_code=status.HTTP_201_CREATED)
async def create_quote(
    data: QuoteCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
):
    return await service.create_quote(db, data)


@router.get("/quotes/{quote_id}", response_model=QuoteResponse)
async def get_quote(
    quote_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
):
    quote = await service.get_quote(db, quote_id)
    if quote is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quote not found")
    return quote


@router.put("/quotes/{quote_id}/status", response_model=QuoteResponse)
async def update_quote_status(
    quote_id: uuid.UUID,
    data: QuoteStatusUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
):
    quote = await service.update_quote_status(db, quote_id, data.status)
    if quote is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quote not found")
    return quote


# ---------------------------------------------------------------------------
# Sales Orders
# ---------------------------------------------------------------------------

@router.get("/orders", response_model=list[SalesOrderResponse])
async def list_sales_orders(
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
    order_status: str | None = None,
    contact_id: uuid.UUID | None = None,
    skip: int = 0,
    limit: int = 50,
):
    return await service.list_sales_orders(
        db, status=order_status, contact_id=contact_id, skip=skip, limit=limit
    )


@router.post("/orders", response_model=SalesOrderResponse, status_code=status.HTTP_201_CREATED)
async def create_sales_order(
    data: SalesOrderCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
):
    return await service.create_sales_order(db, data)


@router.get("/orders/{order_id}", response_model=SalesOrderResponse)
async def get_sales_order(
    order_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
):
    order = await service.get_sales_order(db, order_id)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sales order not found")
    return order


@router.put("/orders/{order_id}/status", response_model=SalesOrderResponse)
async def update_sales_order_status(
    order_id: uuid.UUID,
    data: SalesOrderStatusUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
):
    order = await service.update_sales_order_status(db, order_id, data.status)
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sales order not found")
    return order
