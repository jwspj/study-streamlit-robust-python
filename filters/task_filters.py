from typing import Callable
from domain.models import Task
from domain.enums import TaskStatus, Priority

TaskFilter = Callable[[list[Task]], list[Task]]
# タスクのリストを受け取って、フィルタリングされたタスクのリストを返す関数の型エイリアス
# collableとは、関数やメソッドなど、呼び出し可能なオブジェクトの型を表すためのものです。
# TaskFilterは、タスクのリストを受け取って、フィルタリングされたタスクのリストを返す関数の型エイリアスとして定義されています。

def by_status(statuses: list[TaskStatus]) -> TaskFilter:
    def _filter(tasks: list[Task]) -> list[Task]:
        if not statuses:
            return tasks
        return [t for t in tasks if t.status in statuses]
    return _filter # タスクのリストを受け取って、指定されたステータスのタスクだけを返す関数を返す
# Q なぜ_fileterを返すのか, A これにより、by_status関数は特定のステータスでタスクをフィルタリングするための関数を生成することができます。例えば、by_status([TaskStatus.TODO])は、TODOステータスのタスクだけを返す関数を返します。
# Q _filterの命名の意味は？A _filterは、by_status関数内で定義されたローカル関数で、実際のフィルタリング処理を行います。by_status関数は、この_filter関数を返すことで、外部から呼び出されたときに特定のステータスでタスクをフィルタリングする機能を提供します。



def by_priority(priorities: list[Priority]) -> TaskFilter:
    def _filter(tasks: list[Task]) -> list[Task]:
        if not priorities:
            return tasks
        return [t for t in tasks if t.priority in priorities]
    return _filter


def combine(*filters: TaskFilter) -> TaskFilter:
    def _filter(tasks: list[Task]) -> list[Task]:
        for f in filters: # 例えば、combine(by_status([TaskStatus.TODO]), by_priority([Priority.HIGH]))のように、複数のフィルタを組み合わせることができます。
            tasks = f(tasks)
        return tasks
    return _filter



