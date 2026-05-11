from dataclasses import dataclass
from datetime import date
from typing import NewType
from domain.enums import TaskStatus

TaskId = NewType("TaskId", int)  

@dataclass(frozen=True)
class Task():
    id: TaskId # TaskIdはintのサブクラスで、TaskId(1)のようにしてインスタンスを作成できます。
    project_id: int
    title: str
    description: str
    status: TaskStatus # TaskStatusはEnumで定義されているため、TaskStatus.TODOのようにして使用します。
    priority: str
    assignee: str
    deadline: date
    created_at: date
    updated_at: date
 
@dataclass(frozen=True)
class Project():
    id: int
    name: str
    description: str
    created_at: date

@dataclass(frozen=True)
class Member():
    id: int
    name: str
    email: str
    
    
