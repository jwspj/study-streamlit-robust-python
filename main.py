import random
from datetime import date, timedelta

import streamlit as st
from streamlit import session_state as ss
from domain.enums import TaskStatus, Priority
from domain.models import Task, TaskId
from domain.repository import InMemoryTaskRepository

DUMMY_TITLES = [
    "タスク確認",
    "資料作成",
    "バグ修正",
    "機能追加",
    "レビュー対応",
    "テスト実行",
    "ドキュメント更新",
]

DUMMY_DESCRIPTIONS = [
    "入力不要のダミーデータです。",
    "再起動ごとにステータスと優先度がバラバラになります。",
    "テスト用のサンプルタスクです。",
    "ストリームリット表示確認用のタスクです。",
]

DUMMY_ASSIGNEES = ["Alice", "Bob", "Charlie", "Diana", "Eve"]


def _initialize_dummy_tasks(repo: InMemoryTaskRepository, count: int = 15) -> None:
    if repo.list_tasks():
        return

    for index in range(1, count + 1):
        task = Task(
            id=TaskId(index),
            project_id=random.randint(1, 3),
            title=f"{random.choice(DUMMY_TITLES)} {index}",
            description=random.choice(DUMMY_DESCRIPTIONS),
            status=random.choice(list(TaskStatus)),
            priority=random.choice(list(Priority)),
            assignee=random.choice(DUMMY_ASSIGNEES),
            deadline=date.today() + timedelta(days=random.randint(1, 30)),
            created_at=date.today() - timedelta(days=random.randint(0, 10)),
            updated_at=date.today(),
        )
        repo.add_task(task)


if "repo" not in ss:
    ss["repo"] = InMemoryTaskRepository()
    _initialize_dummy_tasks(ss["repo"])

st.navigation(
    {
        "":[st.Page("pages/dashboard.py", title="ダッシュボード")],
        "<タスク>":[
            st.Page("pages/task_form.py", title="a. タスク作成"),
            st.Page("pages/task_list.py", title="b. タスク一覧")
        ],
    }
).run()