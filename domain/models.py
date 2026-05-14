from dataclasses import dataclass
from datetime import date
from typing import NewType, Optional
from domain.enums import TaskStatus, Priority

TaskId = NewType("TaskId", int)  

@dataclass(frozen=True)
class Task():
    id: TaskId # TaskIdはintのサブクラスで、TaskId(1)のようにしてインスタンスを作成できます。
    project_id: int
    title: str
    description: Optional[str]
    status: TaskStatus # TaskStatusはEnumで定義されているため、TaskStatus.TODOのようにして使用します。
    priority: Priority # PriorityもEnumで定義されているため、Priority.HIGHのようにして使用します。
    assignee: Optional[str]
    deadline: Optional[date] # Optional型はPythonの標準ライブラリのOptionalクラスを使用します。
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
    
    
