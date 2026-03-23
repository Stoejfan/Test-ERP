from __future__ import annotations

import uuid

from sqlalchemy import Boolean, Date, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.core.auth.models import TimestampMixin


class Department(TimestampMixin, Base):
    __tablename__ = "departments"

    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    employees: Mapped[list[Employee]] = relationship("Employee", back_populates="department")


class Employee(TimestampMixin, Base):
    __tablename__ = "employees"

    employee_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    user_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    department_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("departments.id", ondelete="SET NULL"), nullable=True
    )
    position: Mapped[str | None] = mapped_column(String(255), nullable=True)
    hire_date: Mapped[object | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="active", nullable=False)
    # active/inactive/terminated
    manager_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("employees.id"), nullable=True
    )
    salary: Mapped[object | None] = mapped_column(Numeric(12, 2), nullable=True)

    department: Mapped[Department | None] = relationship("Department", back_populates="employees")
    manager: Mapped[Employee | None] = relationship(
        "Employee", remote_side="Employee.id", back_populates="direct_reports"
    )
    direct_reports: Mapped[list[Employee]] = relationship("Employee", back_populates="manager")
    leave_requests: Mapped[list[LeaveRequest]] = relationship(
        "LeaveRequest", foreign_keys="LeaveRequest.employee_id", back_populates="employee"
    )
    payroll_items: Mapped[list[PayrollItem]] = relationship("PayrollItem", back_populates="employee")


class LeaveType(TimestampMixin, Base):
    __tablename__ = "leave_types"

    name: Mapped[str] = mapped_column(String(100), nullable=False)
    default_days: Mapped[int] = mapped_column(Integer, default=14, nullable=False)
    is_paid: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    leave_requests: Mapped[list[LeaveRequest]] = relationship("LeaveRequest", back_populates="leave_type")


class LeaveRequest(TimestampMixin, Base):
    __tablename__ = "leave_requests"

    employee_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("employees.id", ondelete="CASCADE"), nullable=False
    )
    leave_type_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("leave_types.id"), nullable=False
    )
    start_date: Mapped[object] = mapped_column(Date, nullable=False)
    end_date: Mapped[object] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    # pending/approved/rejected
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    approved_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("employees.id"), nullable=True
    )

    employee: Mapped[Employee] = relationship(
        "Employee", foreign_keys=[employee_id], back_populates="leave_requests"
    )
    leave_type: Mapped[LeaveType] = relationship("LeaveType", back_populates="leave_requests")
    approver: Mapped[Employee | None] = relationship(
        "Employee", foreign_keys=[approved_by]
    )


class PayrollRun(TimestampMixin, Base):
    __tablename__ = "payroll_runs"

    period_start: Mapped[object] = mapped_column(Date, nullable=False)
    period_end: Mapped[object] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
    # draft/processing/completed
    total_gross: Mapped[object] = mapped_column(Numeric(15, 2), default=0, nullable=False)
    total_net: Mapped[object] = mapped_column(Numeric(15, 2), default=0, nullable=False)

    items: Mapped[list[PayrollItem]] = relationship(
        "PayrollItem", back_populates="run", cascade="all, delete-orphan"
    )


class PayrollItem(TimestampMixin, Base):
    __tablename__ = "payroll_items"

    run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("payroll_runs.id", ondelete="CASCADE"), nullable=False
    )
    employee_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False
    )
    gross: Mapped[object] = mapped_column(Numeric(12, 2), nullable=False)
    deductions: Mapped[object] = mapped_column(Numeric(12, 2), default=0, nullable=False)
    net: Mapped[object] = mapped_column(Numeric(12, 2), nullable=False)

    run: Mapped[PayrollRun] = relationship("PayrollRun", back_populates="items")
    employee: Mapped[Employee] = relationship("Employee", back_populates="payroll_items")
