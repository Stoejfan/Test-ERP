from __future__ import annotations

import uuid
from decimal import Decimal
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.modules.projects.models import Milestone, Project, Task, TimeEntry
from app.modules.projects.schemas import (
    MilestoneCreate,
    ProjectCreate,
    TaskCreate,
    TaskUpdate,
    TimeEntryCreate,
)


# ---------------------------------------------------------------------------
# Projects
# ---------------------------------------------------------------------------

async def list_projects(
    db: AsyncSession,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
) -> list[Project]:
    stmt = select(Project)
    if status:
        stmt = stmt.where(Project.status == status)
    stmt = stmt.offset(skip).limit(limit).order_by(Project.created_at.desc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_project(db: AsyncSession, project_id: uuid.UUID) -> Optional[Project]:
    stmt = (
        select(Project)
        .where(Project.id == project_id)
        .options(selectinload(Project.tasks), selectinload(Project.milestones))
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_project(
    db: AsyncSession, data: ProjectCreate, owner_id: uuid.UUID
) -> Project:
    project = Project(
        name=data.name,
        description=data.description,
        start_date=data.start_date,
        end_date=data.end_date,
        budget=data.budget,
        owner_id=owner_id,
    )
    db.add(project)
    await db.flush()
    await db.refresh(project)
    return project


# ---------------------------------------------------------------------------
# Tasks
# ---------------------------------------------------------------------------

async def list_tasks(
    db: AsyncSession,
    project_id: Optional[uuid.UUID] = None,
    assignee_id: Optional[uuid.UUID] = None,
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Task]:
    stmt = select(Task)
    if project_id:
        stmt = stmt.where(Task.project_id == project_id)
    if assignee_id:
        stmt = stmt.where(Task.assignee_id == assignee_id)
    if status:
        stmt = stmt.where(Task.status == status)
    stmt = stmt.offset(skip).limit(limit).order_by(Task.created_at.desc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def get_task(db: AsyncSession, task_id: uuid.UUID) -> Optional[Task]:
    stmt = select(Task).where(Task.id == task_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def create_task(db: AsyncSession, data: TaskCreate) -> Task:
    task = Task(
        project_id=data.project_id,
        title=data.title,
        description=data.description,
        priority=data.priority,
        assignee_id=data.assignee_id,
        due_date=data.due_date,
        estimated_hours=data.estimated_hours,
        parent_id=data.parent_id,
    )
    db.add(task)
    await db.flush()
    await db.refresh(task)
    return task


async def update_task(
    db: AsyncSession, task_id: uuid.UUID, data: TaskUpdate
) -> Optional[Task]:
    task = await get_task(db, task_id)
    if task is None:
        return None
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)
    await db.flush()
    await db.refresh(task)
    return task


# ---------------------------------------------------------------------------
# Time Entries
# ---------------------------------------------------------------------------

async def log_time(
    db: AsyncSession, data: TimeEntryCreate, employee_id: uuid.UUID
) -> TimeEntry:
    entry = TimeEntry(
        task_id=data.task_id,
        employee_id=employee_id,
        date=data.date,
        hours=data.hours,
        description=data.description,
    )
    db.add(entry)
    await db.flush()
    await db.refresh(entry)
    return entry


# ---------------------------------------------------------------------------
# Project Summary
# ---------------------------------------------------------------------------

async def get_project_summary(db: AsyncSession, project_id: uuid.UUID) -> dict:
    project = await get_project(db, project_id)
    if project is None:
        return {}

    total_tasks_stmt = select(func.count(Task.id)).where(Task.project_id == project_id)
    completed_tasks_stmt = select(func.count(Task.id)).where(
        Task.project_id == project_id, Task.status == "done"
    )
    total_hours_stmt = select(func.sum(TimeEntry.hours)).join(Task).where(
        Task.project_id == project_id
    )

    total_tasks = (await db.execute(total_tasks_stmt)).scalar() or 0
    completed_tasks = (await db.execute(completed_tasks_stmt)).scalar() or 0
    total_hours = (await db.execute(total_hours_stmt)).scalar() or Decimal("0")

    budget_used_pct = 0.0
    if project.budget and project.budget > 0:
        # Rough estimate: hours * average rate placeholder
        budget_used_pct = min(float(total_hours) / float(project.budget) * 100, 100.0)

    return {
        "project_id": str(project_id),
        "name": project.name,
        "status": project.status,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "total_hours": float(total_hours),
        "budget_used_pct": round(budget_used_pct, 2),
    }


# ---------------------------------------------------------------------------
# Milestones
# ---------------------------------------------------------------------------

async def list_milestones(
    db: AsyncSession, project_id: uuid.UUID
) -> list[Milestone]:
    stmt = select(Milestone).where(Milestone.project_id == project_id).order_by(Milestone.due_date)
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def create_milestone(db: AsyncSession, data: MilestoneCreate) -> Milestone:
    milestone = Milestone(
        project_id=data.project_id,
        name=data.name,
        due_date=data.due_date,
    )
    db.add(milestone)
    await db.flush()
    await db.refresh(milestone)
    return milestone
