from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.hr.models import Department, Employee, LeaveRequest
from app.modules.hr.schemas import DepartmentCreate, EmployeeCreate, LeaveRequestCreate


# ---------------------------------------------------------------------------
# Employees
# ---------------------------------------------------------------------------

async def list_employees(
    db: AsyncSession,
    department_id: Optional[uuid.UUID] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
) -> list[Employee]:
    stmt = select(Employee)
    if department_id:
        stmt = stmt.where(Employee.department_id == department_id)
    if status:
        stmt = stmt.where(Employee.status == status)
    stmt = stmt.offset(skip).limit(limit).order_by(Employee.last_name, Employee.first_name)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_employee(db: AsyncSession, employee_id: uuid.UUID) -> Optional[Employee]:
    stmt = select(Employee).where(Employee.id == employee_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_employee(db: AsyncSession, data: EmployeeCreate) -> Employee:
    employee = Employee(
        employee_number=data.employee_number,
        first_name=data.first_name,
        last_name=data.last_name,
        email=data.email,
        department_id=data.department_id,
        position=data.position,
        hire_date=data.hire_date,
        status=data.status,
        manager_id=data.manager_id,
        salary=data.salary,
        user_id=data.user_id,
    )
    db.add(employee)
    await db.flush()
    await db.refresh(employee)
    return employee


# ---------------------------------------------------------------------------
# Leave Requests
# ---------------------------------------------------------------------------

async def create_leave_request(
    db: AsyncSession, data: LeaveRequestCreate, employee_id: uuid.UUID
) -> LeaveRequest:
    request = LeaveRequest(
        employee_id=employee_id,
        leave_type_id=data.leave_type_id,
        start_date=data.start_date,
        end_date=data.end_date,
        notes=data.notes,
    )
    db.add(request)
    await db.flush()
    await db.refresh(request)
    return request


async def approve_leave_request(
    db: AsyncSession, request_id: uuid.UUID, approver_id: uuid.UUID
) -> Optional[LeaveRequest]:
    stmt = select(LeaveRequest).where(LeaveRequest.id == request_id)
    result = await db.execute(stmt)
    request = result.scalar_one_or_none()
    if request is None:
        return None
    request.status = "approved"
    request.approved_by = approver_id
    await db.flush()
    await db.refresh(request)
    return request


async def list_leave_requests(
    db: AsyncSession,
    employee_id: Optional[uuid.UUID] = None,
    status: Optional[str] = None,
) -> list[LeaveRequest]:
    stmt = select(LeaveRequest)
    if employee_id:
        stmt = stmt.where(LeaveRequest.employee_id == employee_id)
    if status:
        stmt = stmt.where(LeaveRequest.status == status)
    stmt = stmt.order_by(LeaveRequest.created_at.desc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


# ---------------------------------------------------------------------------
# Departments
# ---------------------------------------------------------------------------

async def list_departments(db: AsyncSession) -> list[Department]:
    stmt = select(Department).order_by(Department.name)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def create_department(db: AsyncSession, data: DepartmentCreate) -> Department:
    department = Department(
        name=data.name,
        description=data.description,
    )
    db.add(department)
    await db.flush()
    await db.refresh(department)
    return department
