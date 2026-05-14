import streamlit as st
from streamlit import session_state as ss
from domain.models import Task, TaskId
from domain.enums import TaskStatus, Priority
from domain.repository import InMemoryTaskRepository
from schemas.forms import TaskCreateForm
from datetime import date
from pydantic import ValidationError

PRIORITY_LABELS = {                                                                                                                           
      Priority.LOW:      "低",
      Priority.MEDIUM:   "中",                                                                                                                  
      Priority.HIGH:     "高",
      Priority.CRITICAL: "緊急",                                                                                                                
  }  


st.title("タスク作成フォーム")


# フォームの入力を受け取る
with st.form("task_form"):
    project_id = st.number_input("プロジェクトID", min_value=1, step=1)
    title = st.text_input("タイトル")
    description = st.text_area("説明")
    # status = st.selectbox("ステータス", options=[status.value for status in TaskStatus])
    # status = TaskStatus.TODO.value  # タスク作成時は常にTODOからスタートするようにする    
    # priority = st.selectbox("優先度", options=[priority.value for priority in Priority])
    priority = st.selectbox(
      label="優先度",
      options=list(Priority),           # Enum 全メンバー                                                                                      
      index=1,                          # デフォルト: MEDIUM                                                                                  
      format_func=lambda p: PRIORITY_LABELS[p],     # 表示: "LOW", "MEDIUM" ...                                                                            
  )    
    assignee = st.text_input("担当者")
    deadline = st.date_input("締め切り日")
    submit_button = st.form_submit_button("作成")
# フォームが送信されたときの処理
if submit_button:
    try:
        # フォームのデータをバリデーションする
        task_form = TaskCreateForm(
            project_id=project_id,
            title=title,
            description=description,
            status=TaskStatus.TODO, # タスク作成時は常にTODOからスタートするようにする
            priority=Priority(priority),
            assignee=assignee,
            deadline=deadline
        )
        # バリデーションが成功したらタスクを作成する
        
        existing = st.session_state["repo"].list_tasks()
        new_id = TaskId(len(existing) + 1)     
        new_task = Task(
            id=new_id,
            project_id=task_form.project_id,
            title=task_form.title,
            description=task_form.description,
            status=task_form.status,
            priority=task_form.priority,  # Enumの値を文字列として保存
            assignee=task_form.assignee,
            deadline=task_form.deadline,
            created_at=date.today(),
            updated_at=date.today()
        )
        st.success(f"タスク '{new_task.title}' が作成されました！")
        ss["repo"].add_task(new_task)
        
        st.write(f"現在のタスク数: {len(ss['repo'].list_tasks())}")
        st.write(f"タスクID: {new_task.id}, タイトル: {new_task.title}, ステータス: {new_task.status}, 優先度: {new_task.priority}, 担当者: {new_task.assignee}, 締め切り日: {new_task.deadline}")
        
        # st.switch_page("task_list")  # タスク一覧ページに遷移
        # タスクの詳細を表示する
    except ValidationError as e:
        st.error(f"入力エラー: {e}")