from __future__ import annotations

from typing import Optional

from app.core.ai.tools import ai_tool


@ai_tool(
    name="get_project_list",
    description="List all projects, optionally filtered by status (active/completed/on_hold/cancelled).",
    module="projects",
    permission="projects.project.read",
)
async def get_project_list(db, status: Optional[str] = None) -> list[dict]:
    """Return a list of projects with their basic details and current status."""
    from app.modules.projects.service import list_projects

    projects = await list_projects(db, status=status, limit=50)
    return [
        {
            "id": str(p.id),
            "name": p.name,
            "status": p.status,
            "start_date": str(p.start_date) if p.start_date else None,
            "end_date": str(p.end_date) if p.end_date else None,
            "budget": float(p.budget) if p.budget else None,
        }
        for p in projects
    ]


@ai_tool(
    name="create_task_tool",
    description="Create a new task in a project with optional priority and assignee.",
    module="projects",
    permission="projects.task.create",
)
async def create_task_tool(
    db,
    project_id: str,
    title: str,
    priority: str = "medium",
    assignee_email: Optional[str] = None,
) -> dict:
    """Create a new task in the specified project. priority must be low/medium/high/urgent.
    If assignee_email is provided, the task will be assigned to that user if found."""
    import uuid as uuid_lib
    from app.modules.projects.schemas import TaskCreate
    from app.modules.projects.service import create_task

    assignee_id = None
    if assignee_email:
        from sqlalchemy import select
        from app.core.auth.models import User
        stmt = select(User).where(User.email == assignee_email)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        if user:
            assignee_id = user.id

    data = TaskCreate(
        project_id=uuid_lib.UUID(project_id),
        title=title,
        priority=priority,
        assignee_id=assignee_id,
    )
    task = await create_task(db, data)
    return {
        "id": str(task.id),
        "title": task.title,
        "status": task.status,
        "priority": task.priority,
        "project_id": str(task.project_id),
        "assignee_id": str(task.assignee_id) if task.assignee_id else None,
    }


@ai_tool(
    name="get_project_status",
    description="Get a detailed summary of a project including task completion and hours logged.",
    module="projects",
    permission="projects.project.read",
)
async def get_project_status(db, project_id: str) -> dict:
    """Return a summary of the project: total tasks, completed tasks, hours logged, and budget usage percentage."""
    import uuid as uuid_lib
    from app.modules.projects.service import get_project_summary

    return await get_project_summary(db, uuid_lib.UUID(project_id))


@ai_tool(
    name="list_my_tasks",
    description="List tasks assigned to the currently authenticated user, optionally filtered by status.",
    module="projects",
    permission="projects.task.read",
)
async def list_my_tasks(db, user_id: str, status: Optional[str] = None) -> list[dict]:
    """Return a list of tasks assigned to the current user. Filter by status: todo/in_progress/review/done."""
    import uuid as uuid_lib
    from app.modules.projects.service import list_tasks

    tasks = await list_tasks(
        db,
        assignee_id=uuid_lib.UUID(user_id),
        status=status,
        limit=100,
    )
    return [
        {
            "id": str(t.id),
            "title": t.title,
            "status": t.status,
            "priority": t.priority,
            "project_id": str(t.project_id),
            "due_date": str(t.due_date) if t.due_date else None,
        }
        for t in tasks
    ]
