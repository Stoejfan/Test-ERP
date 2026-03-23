from __future__ import annotations

from typing import Optional

from app.core.ai.tools import ai_tool


@ai_tool(
    name="get_invoice_list",
    description="List invoices from the finance module, optionally filtered by status and/or type (payable/receivable).",
    module="finance",
    permission="finance.invoice.read",
)
async def get_invoice_list(
    db,
    status: Optional[str] = None,
    type: Optional[str] = None,
) -> list[dict]:
    """Return a list of invoices. Filter by status (draft/sent/paid/cancelled) or type (payable/receivable)."""
    from app.modules.finance.service import list_invoices

    invoices = await list_invoices(db, status=status, type=type, limit=50)
    return [
        {
            "id": str(inv.id),
            "number": inv.number,
            "type": inv.type,
            "contact_name": inv.contact_name,
            "status": inv.status,
            "total": float(inv.total),
            "currency": inv.currency,
            "date": str(inv.date),
            "due_date": str(inv.due_date) if inv.due_date else None,
        }
        for inv in invoices
    ]


@ai_tool(
    name="get_financial_summary",
    description="Get a high-level financial summary including total receivables, payables, and overdue invoice count.",
    module="finance",
    permission="finance.invoice.read",
)
async def get_financial_summary_tool(db) -> dict:
    """Return the overall financial summary: total receivable, total payable, and number of overdue invoices."""
    from app.modules.finance.service import get_financial_summary

    return await get_financial_summary(db)


@ai_tool(
    name="create_invoice_tool",
    description="Create a new invoice for a contact with a specified amount and currency.",
    module="finance",
    permission="finance.invoice.create",
)
async def create_invoice_tool(
    db,
    contact_name: str,
    type: str,
    amount: float,
    currency: str = "USD",
) -> dict:
    """Create a new invoice. type must be 'payable' or 'receivable'. Returns the created invoice details."""
    import uuid
    from datetime import date
    from decimal import Decimal
    from app.modules.finance.schemas import InvoiceCreate, InvoiceLineCreate
    from app.modules.finance.service import create_invoice

    invoice_number = f"INV-{uuid.uuid4().hex[:8].upper()}"
    data = InvoiceCreate(
        number=invoice_number,
        type=type,
        contact_name=contact_name,
        date=date.today(),
        currency=currency,
        lines=[
            InvoiceLineCreate(
                description="Services rendered",
                quantity=Decimal("1"),
                unit_price=Decimal(str(amount)),
                tax_rate=Decimal("0"),
            )
        ],
    )
    invoice = await create_invoice(db, data)
    return {
        "id": str(invoice.id),
        "number": invoice.number,
        "status": invoice.status,
        "total": float(invoice.total),
        "currency": invoice.currency,
    }


@ai_tool(
    name="get_account_balance",
    description="Look up a chart-of-accounts entry by its account code and return balance information.",
    module="finance",
    permission="finance.account.read",
)
async def get_account_balance(db, account_code: str) -> dict:
    """Retrieve account details for the given account code from the chart of accounts."""
    from sqlalchemy import select
    from app.modules.finance.models import Account

    stmt = select(Account).where(Account.code == account_code)
    result = await db.execute(stmt)
    account = result.scalar_one_or_none()
    if account is None:
        return {"error": f"Account with code '{account_code}' not found"}
    return {
        "id": str(account.id),
        "code": account.code,
        "name": account.name,
        "type": account.type,
        "is_active": account.is_active,
    }
