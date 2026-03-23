from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.finance.models import (
    Account,
    Budget,
    Invoice,
    InvoiceLine,
    JournalEntry,
    JournalLine,
    Payment,
)
from app.modules.finance.schemas import (
    AccountCreate,
    BudgetCreate,
    InvoiceCreate,
    JournalEntryCreate,
    PaymentCreate,
)


# ---------------------------------------------------------------------------
# Invoice
# ---------------------------------------------------------------------------

async def list_invoices(
    db: AsyncSession,
    status: Optional[str] = None,
    type: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
) -> list[Invoice]:
    stmt = select(Invoice).options(selectinload(Invoice.lines))
    if status:
        stmt = stmt.where(Invoice.status == status)
    if type:
        stmt = stmt.where(Invoice.type == type)
    stmt = stmt.offset(skip).limit(limit).order_by(Invoice.created_at.desc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_invoice(db: AsyncSession, invoice_id: uuid.UUID) -> Optional[Invoice]:
    stmt = select(Invoice).where(Invoice.id == invoice_id).options(selectinload(Invoice.lines))
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_invoice(db: AsyncSession, data: InvoiceCreate) -> Invoice:
    subtotal = Decimal("0")
    tax_total = Decimal("0")
    lines = []
    for line_data in data.lines:
        amount = line_data.quantity * line_data.unit_price
        tax_amount = amount * (line_data.tax_rate / Decimal("100"))
        subtotal += amount
        tax_total += tax_amount
        lines.append(InvoiceLine(
            description=line_data.description,
            quantity=line_data.quantity,
            unit_price=line_data.unit_price,
            tax_rate=line_data.tax_rate,
            amount=amount,
        ))

    invoice = Invoice(
        number=data.number,
        type=data.type,
        contact_name=data.contact_name,
        contact_email=data.contact_email,
        date=data.date,
        due_date=data.due_date,
        currency=data.currency,
        notes=data.notes,
        subtotal=subtotal,
        tax=tax_total,
        total=subtotal + tax_total,
        lines=lines,
    )
    db.add(invoice)
    await db.flush()
    await db.refresh(invoice)
    return invoice


async def update_invoice_status(db: AsyncSession, invoice_id: uuid.UUID, status: str) -> Optional[Invoice]:
    invoice = await get_invoice(db, invoice_id)
    if invoice is None:
        return None
    invoice.status = status
    await db.flush()
    return invoice


# ---------------------------------------------------------------------------
# Account
# ---------------------------------------------------------------------------

async def list_accounts(db: AsyncSession) -> list[Account]:
    stmt = select(Account).where(Account.is_active == True).order_by(Account.code)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def create_account(db: AsyncSession, data: AccountCreate) -> Account:
    account = Account(
        code=data.code,
        name=data.name,
        type=data.type,
        parent_id=data.parent_id,
        is_active=data.is_active,
    )
    db.add(account)
    await db.flush()
    await db.refresh(account)
    return account


# ---------------------------------------------------------------------------
# Journal Entry
# ---------------------------------------------------------------------------

async def create_journal_entry(db: AsyncSession, data: JournalEntryCreate) -> JournalEntry:
    lines = [
        JournalLine(
            account_id=line.account_id,
            debit=line.debit,
            credit=line.credit,
            description=line.description,
        )
        for line in data.lines
    ]
    entry = JournalEntry(
        date=data.date,
        description=data.description,
        reference=data.reference,
        lines=lines,
    )
    db.add(entry)
    await db.flush()
    await db.refresh(entry)
    return entry


async def list_journal_entries(
    db: AsyncSession, skip: int = 0, limit: int = 50
) -> list[JournalEntry]:
    stmt = (
        select(JournalEntry)
        .options(selectinload(JournalEntry.lines))
        .offset(skip)
        .limit(limit)
        .order_by(JournalEntry.date.desc())
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())


# ---------------------------------------------------------------------------
# Payment
# ---------------------------------------------------------------------------

async def create_payment(db: AsyncSession, data: PaymentCreate) -> Payment:
    payment = Payment(
        invoice_id=data.invoice_id,
        amount=data.amount,
        date=data.date,
        method=data.method,
        reference=data.reference,
    )
    db.add(payment)
    await db.flush()
    await db.refresh(payment)
    return payment


# ---------------------------------------------------------------------------
# Financial Summary
# ---------------------------------------------------------------------------

async def get_financial_summary(db: AsyncSession) -> dict:
    today = date.today()

    receivable_stmt = select(func.sum(Invoice.total)).where(
        Invoice.type == "receivable", Invoice.status != "paid"
    )
    payable_stmt = select(func.sum(Invoice.total)).where(
        Invoice.type == "payable", Invoice.status != "paid"
    )
    overdue_stmt = select(func.count(Invoice.id)).where(
        Invoice.due_date < today, Invoice.status.not_in(["paid", "cancelled"])
    )

    total_receivable = (await db.execute(receivable_stmt)).scalar() or Decimal("0")
    total_payable = (await db.execute(payable_stmt)).scalar() or Decimal("0")
    overdue_count = (await db.execute(overdue_stmt)).scalar() or 0

    return {
        "total_receivable": float(total_receivable),
        "total_payable": float(total_payable),
        "overdue_count": overdue_count,
    }
