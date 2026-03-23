from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


# ---------------------------------------------------------------------------
# Department
# ---------------------------------------------------------------------------

class DepartmentCreate(BaseModel):
    name: str
    description: Optional[str] = None


class DepartmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: Optional[str] = None
    created_at: datetime


# ---------------------------------------------------------------------------
# Employee
# ---------------------------------------------------------------------------

class EmployeeCreate(BaseModel):
    employee_number: str
    first_name: str
    last_name: str
    email: str
    department_id: Optional[uuid.UUID] = None
    position: Optional[str] = None
    hire_date: Optional[date] = None
    status: str = "active"
    manager_id: Optional[uuid.UUID] = None
    salary: Optional[Decimal] = None
    user_id: Optional[uuid.UUID] = None


class EmployeeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    employee_number: str
    first_name: str
    last_name: str
    email: str
    department_id: Optional[uuid.UUID] = None
    position: Optional[str] = None
    hire_date: Optional[date] = None
    status: str
    manager_id: Optional[uuid.UUID] = None
    salary: Optional[Decimal] = None
    user_id: Optional[uuid.UUID] = None
    created_at: datetime


# ---------------------------------------------------------------------------
# Leave Type
# ---------------------------------------------------------------------------

class LeaveTypeCreate(BaseModel):
    name: str
    default_days: int = 14
    is_paid: bool = True


class LeaveTypeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    default_days: int
    is_paid: bool
    created_at: datetime


# ---------------------------------------------------------------------------
# Leave Request
# ---------------------------------------------------------------------------

class LeaveRequestCreate(BaseModel):
    leave_type_id: uuid.UUID
    start_date: date
    end_date: date
    notes: Optional[str] = None


class LeaveRequestResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    employee_id: uuid.UUID
    leave_type_id: uuid.UUID
    start_date: date
    end_date: date
    status: str
    notes: Optional[str] = None
    approved_by: Optional[uuid.UUID] = None
    created_at: datetime


# ---------------------------------------------------------------------------
# Payroll Run
# ---------------------------------------------------------------------------

class PayrollRunCreate(BaseModel):
    period_start: date
    period_end: date


class PayrollRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    period_start: date
    period_end: date
    status: str
    total_gross: Decimal
    total_net: Decimal
    created_at: datetime


# ---------------------------------------------------------------------------
# Payroll Item
# ---------------------------------------------------------------------------

class PayrollItemCreate(BaseModel):
    run_id: uuid.UUID
    employee_id: uuid.UUID
    gross: Decimal
    deductions: Decimal = Decimal("0")
    net: Decimal


class PayrollItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    run_id: uuid.UUID
    employee_id: uuid.UUID
    gross: Decimal
    deductions: Decimal
    net: Decimal
    created_at: datetime
