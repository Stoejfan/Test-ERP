from __future__ import annotations

import uuid

from sqlalchemy import Boolean, Date, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.core.auth.models import TimestampMixin


class Account(TimestampMixin, Base):
    __tablename__ = "accounts"

    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False)  # asset/liability/equity/revenue/expense
    parent_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    parent: Mapped[Account | None] = relationship("Account", remote_side="Account.id", back_populates="children")
    children: Mapped[list[Account]] = relationship("Account", back_populates="parent")
    journal_lines: Mapped[list[JournalLine]] = relationship("JournalLine", back_populates="account")
    budget_lines: Mapped[list[BudgetLine]] = relationship("BudgetLine", back_populates="account")


class JournalEntry(TimestampMixin, Base):
    __tablename__ = "journal_entries"

    date: Mapped[object] = mapped_column(Date, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
    reference: Mapped[str | None] = mapped_column(String(100), nullable=True)

    lines: Mapped[list[JournalLine]] = relationship("JournalLine", back_populates="entry", cascade="all, delete-orphan")


class JournalLine(TimestampMixin, Base):
    __tablename__ = "journal_lines"

    entry_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("journal_entries.id", ondelete="CASCADE"), nullable=False
    )
    account_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=False
    )
    debit: Mapped[object] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    credit: Mapped[object] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    entry: Mapped[JournalEntry] = relationship("JournalEntry", back_populates="lines")
    account: Mapped[Account] = relationship("Account", back_populates="journal_lines")


class Invoice(TimestampMixin, Base):
    __tablename__ = "invoices"

    number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    type: Mapped[str] = mapped_column(String(20), nullable=False)  # payable/receivable
    contact_name: Mapped[str] = mapped_column(String(255), nullable=False)
    contact_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    date: Mapped[object] = mapped_column(Date, nullable=False)
    due_date: Mapped[object | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
    subtotal: Mapped[object] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    tax: Mapped[object] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    total: Mapped[object] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    lines: Mapped[list[InvoiceLine]] = relationship("InvoiceLine", back_populates="invoice", cascade="all, delete-orphan")
    payments: Mapped[list[Payment]] = relationship("Payment", back_populates="invoice")


class InvoiceLine(TimestampMixin, Base):
    __tablename__ = "invoice_lines"

    invoice_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("invoices.id", ondelete="CASCADE"), nullable=False
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    quantity: Mapped[object] = mapped_column(Numeric(10, 2), nullable=False)
    unit_price: Mapped[object] = mapped_column(Numeric(15, 2), nullable=False)
    tax_rate: Mapped[object] = mapped_column(Numeric(5, 2), default=0, nullable=False)
    amount: Mapped[object] = mapped_column(Numeric(15, 2), nullable=False)

    invoice: Mapped[Invoice] = relationship("Invoice", back_populates="lines")


class Payment(TimestampMixin, Base):
    __tablename__ = "payments"

    invoice_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("invoices.id"), nullable=False
    )
    amount: Mapped[object] = mapped_column(Numeric(15, 2), nullable=False)
    date: Mapped[object] = mapped_column(Date, nullable=False)
    method: Mapped[str] = mapped_column(String(50), nullable=False)
    reference: Mapped[str | None] = mapped_column(String(100), nullable=True)

    invoice: Mapped[Invoice] = relationship("Invoice", back_populates="payments")


class Budget(TimestampMixin, Base):
    __tablename__ = "budgets"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    period_start: Mapped[object] = mapped_column(Date, nullable=False)
    period_end: Mapped[object] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)

    lines: Mapped[list[BudgetLine]] = relationship("BudgetLine", back_populates="budget", cascade="all, delete-orphan")


class BudgetLine(TimestampMixin, Base):
    __tablename__ = "budget_lines"

    budget_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("budgets.id", ondelete="CASCADE"), nullable=False
    )
    account_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=False
    )
    planned_amount: Mapped[object] = mapped_column(Numeric(15, 2), nullable=False)
    actual_amount: Mapped[object] = mapped_column(Numeric(15, 2), default=0, nullable=False)

    budget: Mapped[Budget] = relationship("Budget", back_populates="lines")
    account: Mapped[Account] = relationship("Account", back_populates="budget_lines")
