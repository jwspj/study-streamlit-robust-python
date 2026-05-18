from domain.enums import Priority, TaskStatus
from filters.task_filters import by_priority, by_status, combine
from tests.unit.test_models import make_task


def test_by_status():
    tasks = [
        make_task(id=1, status=TaskStatus.TODO),
        make_task(id=2, status=TaskStatus.IN_PROGRESS),
        make_task(id=3, status=TaskStatus.DONE),
    ]
    filter_todo = by_status([TaskStatus.TODO])
    result = filter_todo(tasks)
    assert len(result) == 1
    assert result[0].status == TaskStatus.TODO


def test_by_priority():
    tasks = [
        make_task(id=1, priority=Priority.LOW),
        make_task(id=2, priority=Priority.HIGH),
        make_task(id=3, priority=Priority.MEDIUM),
    ]
    filter_high = by_priority([Priority.HIGH])
    result = filter_high(tasks)
    assert len(result) == 1
    assert result[0].priority == Priority.HIGH


def test_combine():
    tasks = [
        make_task(id=1, status=TaskStatus.TODO, priority=Priority.LOW),
        make_task(id=2, status=TaskStatus.TODO, priority=Priority.HIGH),
        make_task(id=3, status=TaskStatus.IN_PROGRESS, priority=Priority.HIGH),
    ]
    combined_filter = combine(by_status([TaskStatus.TODO]), by_priority([Priority.HIGH]))
    result = combined_filter(tasks)
    assert len(result) == 1
    assert result[0].status == TaskStatus.TODO
    assert result[0].priority == Priority.HIGH
