from pydantic import BaseModel
from typing import Optional
from domain.enums import TaskStatus, Priority
from datetime import date

class TaskCreateForm(BaseModel):
    project_id: int
    title: str
    description: Optional[str] = None
    status: TaskStatus
    priority: Priority
    assignee: Optional[str] = None
    deadline: Optional[date] = None