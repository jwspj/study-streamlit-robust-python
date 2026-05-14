from pydantic import BaseModel, Field, ValidationError, field_validator
from typing import Optional
from domain.enums import TaskStatus, Priority
from datetime import date


class TaskCreateForm(BaseModel):
    project_id: int
    title: str = Field(min_length=1, max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    status: TaskStatus
    priority: Priority
    assignee: Optional[str] = Field(default=None, max_length=100)
    deadline: Optional[date] = None
    
    @field_validator('deadline')
    def validate_deadline(cls, value):
        if value is not None and value < date.today():
            raise ValueError("Deadline cannot be in the past.")
        return value