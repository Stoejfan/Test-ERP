from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.crm.models import Activity, Contact, Deal
from app.modules.crm.schemas import ActivityCreate, ContactCreate, DealCreate


# ---------------------------------------------------------------------------
# Contacts
# ---------------------------------------------------------------------------

async def list_contacts(
    db: AsyncSession,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
) -> list[Contact]:
    stmt = select(Contact)
    if search:
        stmt = stmt.where(
            Contact.name.ilike(f"%{search}%") | Contact.email.ilike(f"%{search}%")
        )
    stmt = stmt.offset(skip).limit(limit).order_by(Contact.name)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_contact(db: AsyncSession, contact_id: uuid.UUID) -> Optional[Contact]:
    stmt = select(Contact).where(Contact.id == contact_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_contact(
    db: AsyncSession, data: ContactCreate, owner_id: Optional[uuid.UUID] = None
) -> Contact:
    contact = Contact(
        type=data.type,
        name=data.name,
        email=data.email,
        phone=data.phone,
        company=data.company,
        source=data.source,
        tags=data.tags,
        notes=data.notes,
        owner_id=owner_id,
    )
    db.add(contact)
    await db.flush()
    await db.refresh(contact)
    return contact


# ---------------------------------------------------------------------------
# Deals
# ---------------------------------------------------------------------------

async def list_deals(
    db: AsyncSession,
    stage: Optional[str] = None,
    contact_id: Optional[uuid.UUID] = None,
    skip: int = 0,
    limit: int = 50,
) -> list[Deal]:
    stmt = select(Deal)
    if stage:
        stmt = stmt.where(Deal.stage == stage)
    if contact_id:
        stmt = stmt.where(Deal.contact_id == contact_id)
    stmt = stmt.offset(skip).limit(limit).order_by(Deal.created_at.desc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_deal(db: AsyncSession, deal_id: uuid.UUID) -> Optional[Deal]:
    stmt = select(Deal).where(Deal.id == deal_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_deal(
    db: AsyncSession, data: DealCreate, owner_id: Optional[uuid.UUID] = None
) -> Deal:
    deal = Deal(
        name=data.name,
        contact_id=data.contact_id,
        stage=data.stage,
        value=data.value,
        probability=data.probability,
        expected_close=data.expected_close,
        notes=data.notes,
        owner_id=owner_id,
    )
    db.add(deal)
    await db.flush()
    await db.refresh(deal)
    return deal


async def update_deal_stage(
    db: AsyncSession, deal_id: uuid.UUID, stage: str
) -> Optional[Deal]:
    deal = await get_deal(db, deal_id)
    if deal is None:
        return None
    deal.stage = stage
    await db.flush()
    await db.refresh(deal)
    return deal


# ---------------------------------------------------------------------------
# Activities
# ---------------------------------------------------------------------------

async def create_activity(
    db: AsyncSession, data: ActivityCreate, created_by: Optional[uuid.UUID] = None
) -> Activity:
    activity = Activity(
        contact_id=data.contact_id,
        deal_id=data.deal_id,
        type=data.type,
        description=data.description,
        date=data.date,
        created_by=created_by,
    )
    db.add(activity)
    await db.flush()
    await db.refresh(activity)
    return activity


async def list_activities(
    db: AsyncSession,
    contact_id: Optional[uuid.UUID] = None,
    deal_id: Optional[uuid.UUID] = None,
    skip: int = 0,
    limit: int = 50,
) -> list[Activity]:
    stmt = select(Activity)
    if contact_id:
        stmt = stmt.where(Activity.contact_id == contact_id)
    if deal_id:
        stmt = stmt.where(Activity.deal_id == deal_id)
    stmt = stmt.offset(skip).limit(limit).order_by(Activity.date.desc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


# ---------------------------------------------------------------------------
# Pipeline Summary
# ---------------------------------------------------------------------------

async def get_pipeline_summary(db: AsyncSession) -> dict:
    stages = ["lead", "qualified", "proposal", "negotiation", "won", "lost"]
    summary: dict = {"stages": {}, "total_value": 0.0, "total_deals": 0}

    for stage in stages:
        count_stmt = select(func.count(Deal.id)).where(Deal.stage == stage)
        value_stmt = select(func.sum(Deal.value)).where(Deal.stage == stage)
        count = (await db.execute(count_stmt)).scalar() or 0
        value = (await db.execute(value_stmt)).scalar() or 0
        summary["stages"][stage] = {"count": count, "value": float(value)}
        summary["total_deals"] += count
        summary["total_value"] += float(value)

    return summary
