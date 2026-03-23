from __future__ import annotations

import uuid

from sqlalchemy import Date, ForeignKey, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.core.auth.models import TimestampMixin


class Project(TimestampMixin, Base):
    __tablename__ = "projects"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="active", nullable=False)
    # active/completed/on_hold/cancelled
    start_date: Mapped[object | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[object | None] = mapped_column(Date, nullable=True)
    budget: Mapped[object | None] = mapped_column(Numeric(15, 2), nullable=True)
    owner_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    tasks: Mapped[list[Task]] = relationship("Task", back_populates="project", cascade="all, delete-orphan")
    milestones: Mapped[list[Milestone]] = relationship("Milestone", back_populates="project", cascade="all, delete-orphan")


class Task(TimestampMixin, Base):
    __tablename__ = "tasks"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="todo", nullable=False)
    # todo/in_progress/review/done
    priority: Mapped[str] = mapped_column(String(20), default="medium", nullable=False)
    # low/medium/high/urgent
    assignee_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    due_date: Mapped[object | None] = mapped_column(Date, nullable=True)
    estimated_hours: Mapped[object | None] = mapped_column(Numeric(5, 1), nullable=True)
    actual_hours: Mapped[object | None] = mapped_column(Numeric(5, 1), default=0, nullable=True)
    parent_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tasks.id"), nullable=True
    )

    project: Mapped[Project] = relationship("Project", back_populates="tasks")
    subtasks: Mapped[list[Task]] = relationship("Task", remote_side="Task.id", back_populates="parent")
    parent: Mapped[Task | None] = relationship("Task", remote_side="Task.id", back_populates="subtasks", overlaps="subtasks")
    time_entries: Mapped[list[TimeEntry]] = relationship("TimeEntry", back_populates="task", cascade="all, delete-orphan")


class TimeEntry(TimestampMixin, Base):
    __tablename__ = "time_entries"

    task_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False
    )
    employee_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )
    date: Mapped[object] = mapped_column(Date, nullable=False)
    hours: Mapped[object] = mapped_column(Numeric(5, 1), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    task: Mapped[Task] = relationship("Task", back_populates="time_entries")


class Milestone(TimestampMixin, Base):
    __tablename__ = "milestones"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    due_date: Mapped[object] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    # pending/achieved/missed

    project: Mapped[Project] = relationship("Project", back_populates="milestones")
