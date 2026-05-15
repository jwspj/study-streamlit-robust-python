from typing import Callable
from domain.models import Task
from domain.enums import TaskStatus, Priority

TaskFilter = Callable[[Task], list[Task]]

def by_status(statuses: list[TaskStatus]) -> TaskFilter:
    def _filter(tasks: list[Task]) -> list[Task]:
        if not statuses:
            return tasks
        return [t for t in tasks if t.status in statuses]
    return _filter


def by_priority(priorities: list[Priority]) -> TaskFilter:
    def _filter(tasks: list[Task]) -> list[Task]:
        if not priorities:
            return tasks
        return [t for t in tasks if t.priority in priorities]
    return _filter


def combine(*filters: TaskFilter) -> TaskFilter:
    def _filter(tasks: list[Task]) -> list[Task]:
        for t in filters:
            tasks = t(tasks)
        return tasks
    return _filter



