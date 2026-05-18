# domain/repository.py に TaskRepository を実装する
# 不正なステータス遷移を update_status() メソッドで弾く
from abc import ABC, abstractmethod
from typing import List, Optional
from domain.models import Task, Project, Member
from domain.enums import TaskStatus
from storage.memory import InMemoryStorage
from dataclasses import replace


 # ファイルの先頭付近、クラス定義の外に置く
VALID_TRANSITIONS: dict[TaskStatus, list[TaskStatus]] = {                                                                                                                
    TaskStatus.TODO:        [TaskStatus.IN_PROGRESS, TaskStatus.CANCELLED, TaskStatus.REVIEW, TaskStatus.DONE],
    TaskStatus.IN_PROGRESS: [TaskStatus.REVIEW, TaskStatus.TODO, TaskStatus.CANCELLED, TaskStatus.DONE],
    TaskStatus.REVIEW:      [TaskStatus.DONE, TaskStatus.IN_PROGRESS, TaskStatus.TODO, TaskStatus.CANCELLED],
    TaskStatus.DONE:        [],                                                                                                                                           
    TaskStatus.CANCELLED:   [],
}      
  
  
# タスクを追加・取得・更新・削除できるか
# DONE → TODO を試みると例外が出るか
class TaskRepository(ABC):
    @abstractmethod # 抽象メソッドを定義するためのデコレーター
    def add_task(self, task: Task) -> None:
        pass

    @abstractmethod
    def get_task(self, task_id: int) -> Optional[Task]:
        pass

    @abstractmethod
    def update_task(self, task: Task) -> None:
        pass

    @abstractmethod
    def delete_task(self, task_id: int) -> None:
        pass

    @abstractmethod
    def list_tasks(self, project_id: Optional[int] = None) -> List[Task]:
        pass

    @abstractmethod
    def update_status(self, task_id: int, new_status: TaskStatus) -> None:
        pass
    
    
class InMemoryTaskRepository(TaskRepository):
    def __init__(self):
        self._storage = InMemoryStorage()
        
    def add_task(self, task: Task) -> None:
        self._storage.save(task.id, task)
        
    def get_task(self, task_id: int) -> Optional[Task]:
        return self._storage.get(task_id)
    
    def update_task(self, task: Task) -> None:
        if self._storage.get(task.id) is None:
            raise KeyError(f"Task with id {task.id} not found.")
        self._storage.save(task.id, task)
        
    def delete_task(self, task_id: int) -> None:
        self._storage.delete(task_id)
        
    def list_tasks(self, project_id: Optional[int] = None) -> List[Task]:
        tasks = self._storage.list_all()
        if project_id is not None:
            tasks = [task for task in tasks if task.project_id == project_id]
        return tasks
    
    # 不正なステータス遷移をチェック
    def update_status(self, task_id: int, new_status: TaskStatus) -> None:
        task = self.get_task(task_id)
        # VALID_TRANSITIONS = {
        #     TaskStatus.TODO:        [TaskStatus.IN_PROGRESS, TaskStatus.CANCELLED],
        #     TaskStatus.IN_PROGRESS: [TaskStatus.REVIEW, TaskStatus.TODO, TaskStatus.CANCELLED],
        #     TaskStatus.REVIEW:      [TaskStatus.DONE, TaskStatus.IN_PROGRESS],
        #     TaskStatus.DONE:        [],   # 変更不可
        #     TaskStatus.CANCELLED:   [],   # 変更不可                                                        
        # }    
        if task is None:
            raise KeyError(f"Task with id {task_id} not found.")
        
        # 不正なステータス遷移をチェック
        if new_status not in VALID_TRANSITIONS[task.status]:
            raise ValueError(f"Invalid status transition from {task.status} to {new_status}.")
        
        # タスクのステータスを更新
        updated_task = replace(task, status=new_status)  # dataclasses.replace を使用して新しいインスタンスを作成
        self._storage.save(task_id, updated_task)  # 直接ストレージに保存
        