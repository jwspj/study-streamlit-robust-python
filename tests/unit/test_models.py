from datetime import date

import pytest

from domain.enums import Priority, TaskStatus
from domain.models import Task, TaskId
from domain.repository import InMemoryTaskRepository


def make_task(id=1, status=TaskStatus.TODO, priority=Priority.MEDIUM) -> Task:
    return Task(
        id=TaskId(id),
        project_id=1,
        title="テストタスク",
        description="テストの説明",
        status=status,
        priority=priority,
        assignee="テスト担当者",
        deadline=date(2024, 6, 30),
        created_at=date(2024, 6, 1),
        updated_at=date(2024, 6, 1),
    )


def test_add_and_get_task():
    repo = InMemoryTaskRepository()
    task = make_task()
    repo.add_task(task)
    result = repo.get_task(TaskId(1))
    assert result == task


def test_update_task_status():
    repo = InMemoryTaskRepository()
    task = make_task()
    repo.add_task(task)

    # タスクのステータスを更新
    repo.update_status(TaskId(1), TaskStatus.IN_PROGRESS)
    result = repo.get_task(TaskId(1))
    assert result is not None
    assert result.status == TaskStatus.IN_PROGRESS


def test_invalid_status_transition():

    repo = InMemoryTaskRepository()
    task = make_task(status=TaskStatus.DONE)
    repo.add_task(task)

    # DONEからTODOへの遷移は無効
    with pytest.raises(ValueError):
        repo.update_status(TaskId(1), TaskStatus.TODO)


def test_list_tasks():
    repo = InMemoryTaskRepository()
    task1 = make_task(id=1)
    task2 = make_task(id=2, status=TaskStatus.IN_PROGRESS)
    repo.add_task(task1)
    repo.add_task(task2)

    result = repo.list_tasks()
    assert len(result) == 2
    assert task1 in result
    assert task2 in result
