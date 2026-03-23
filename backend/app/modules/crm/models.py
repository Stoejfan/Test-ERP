from __future__ import annotations

import uuid

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.core.auth.models import TimestampMixin


class Contact(TimestampMixin, Base):
    __tablename__ = "contacts"

    type: Mapped[str] = mapped_column(String(20), default="person", nullable=False)
    # person/company
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    company: Mapped[str | None] = mapped_column(String(255), nullable=True)
    source: Mapped[str | None] = mapped_column(String(100), nullable=True)
    tags: Mapped[str | None] = mapped_column(Text, nullable=True)
    owner_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    deals: Mapped[list[Deal]] = relationship("Deal", back_populates="contact")
    activities: Mapped[list[Activity]] = relationship(
        "Activity", foreign_keys="Activity.contact_id", back_populates="contact"
    )


class Deal(TimestampMixin, Base):
    __tablename__ = "deals"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    contact_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("contacts.id", ondelete="SET NULL"), nullable=True
    )
    stage: Mapped[str] = mapped_column(String(50), default="lead", nullable=False)
    # lead/qualified/proposal/negotiation/won/lost
    value: Mapped[object | None] = mapped_column(Numeric(15, 2), nullable=True)
    probability: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    expected_close: Mapped[object | None] = mapped_column(
        __import__("sqlalchemy").Date, nullable=True
    )
    owner_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    contact: Mapped[Contact | None] = relationship("Contact", back_populates="deals")
    activities: Mapped[list[Activity]] = relationship(
        "Activity", foreign_keys="Activity.deal_id", back_populates="deal"
    )


class Activity(TimestampMixin, Base):
    __tablename__ = "activities"

    contact_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("contacts.id", ondelete="SET NULL"), nullable=True
    )
    deal_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("deals.id", ondelete="SET NULL"), nullable=True
    )
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    # call/email/meeting/note
    description: Mapped[str] = mapped_column(Text, nullable=False)
    date: Mapped[object] = mapped_column(DateTime(timezone=True), nullable=False)
    created_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    contact: Mapped[Contact | None] = relationship(
        "Contact", foreign_keys=[contact_id], back_populates="activities"
    )
    deal: Mapped[Deal | None] = relationship(
        "Deal", foreign_keys=[deal_id], back_populates="activities"
    )
