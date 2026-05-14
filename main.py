import streamlit as st
from streamlit import session_state as ss
from domain.repository import InMemoryTaskRepository

# st.write("Hello, World!")

if "repo" not in ss:
    ss["repo"] = InMemoryTaskRepository()

st.navigation(
    {
        "":[st.Page("pages/dashboard.py", title="ダッシュボード")],
        "<タスク>":[
            st.Page("pages/task_form.py", title="a. タスク作成"),
            st.Page("pages/task_list.py", title="b. タスク一覧")
        ],
    }
).run()