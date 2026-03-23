from dataclasses import dataclass, field
from typing import Any

from app.core.events.bus import Event


@dataclass
class InvoiceCreated(Event):
    event_type: str = "invoice.created"
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class InvoicePaid(Event):
    event_type: str = "invoice.paid"
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class ProjectCreated(Event):
    event_type: str = "project.created"
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class TaskCompleted(Event):
    event_type: str = "task.completed"
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class TaskAssigned(Event):
    event_type: str = "task.assigned"
    payload: dict[str, Any] = field(default_factory=dict)
