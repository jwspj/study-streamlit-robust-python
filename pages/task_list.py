import streamlit as st
import pandas as pd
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

# # class TaskStatus(Enum):
#     TODO = auto()
#     IN_PROGRESS = auto()
#     REVIEW = auto()
#     DONE = auto()
#     CANCELLED = auto()
STATUS_LABELS = {
    TaskStatus.TODO: "TODO",
    TaskStatus.IN_PROGRESS: "進行中",
    TaskStatus.REVIEW: "レビュー待ち",
    TaskStatus.DONE: "完了",
    TaskStatus.CANCELLED: "キャンセル",
}

def tasks_to_df(tasks: list[Task]) -> pd.DataFrame:
    return pd.DataFrame([{
        "id":       task.id,                                                                                                     
        "タイトル":  task.title,
        "ステータス": task.status.name,   # Enum → 文字列                                                                        
        "優先度":    PRIORITY_LABELS[task.priority],                                                                             
        "担当者":    task.assignee or "",
        "期限":      task.deadline,                                                                                              
    } for task in tasks])

st.title("タスク一覧")
# タスクのリストを表示する
tasks = ss["repo"].list_tasks()




if not tasks:
    st.info("タスクがありません。")
else:
    df = tasks_to_df(ss["repo"].list_tasks())
    edited_df = st.data_editor(
        df,                                                                                                                          
        column_config={
            "id": st.column_config.NumberColumn(disabled=True),
            "タイトル": st.column_config.TextColumn(disabled=True),
            "ステータス": st.column_config.SelectboxColumn(                                                                          
                options=[s.name for s in TaskStatus],  # 選択肢
                required=True
            ),                                                                                                                       
            "優先度": st.column_config.TextColumn(disabled=True),
            "担当者": st.column_config.TextColumn(disabled=True),                                                                    
        },                                                                                                                           
        hide_index=True,
        use_container_width=True,                                                                                                    
    )    
    # ステータス列の変化を行ごとに比較
    changed = df["ステータス"] != edited_df["ステータス"]                                                                            
                                                                                                                                    
    for idx in df[changed].index:                                                                                                    
        task_id  = TaskId(int(df.loc[idx, "id"]))                                                                                    
        new_status = TaskStatus[edited_df.loc[idx, "ステータス"]]  # 文字列 → Enum                                                   
        try:                                                                                                                         
            ss["repo"].update_status(task_id, new_status)                                                                            
            st.toast(f"ステータスを {new_status.name} に更新しました")                                                               
            st.rerun()                                                                                                               
        except ValueError as e:
            st.toast(str(e), icon="🚨")                                                                                              
            st.rerun()
          
    # for task in tasks:
    #     st.write(f"task: {task}")
    #     # 表形式でタスクを表示する
    #     st.subheader(f"タスクID: {task.id} - {task.title}")
    #     st.write(f"プロジェクトID: {task.project_id}")
    #     st.write(f"説明: {task.description}")
    #     # st.write(f"ステータス: {task.status}")
    #     #  TaskStatus.TODO -> "TODO" のように表示するために、STATUS_LABELS辞書を使用
    #     st.write(f"ステータス: {STATUS_LABELS.get(task.status, '不明')}")
    #     new_status = st.selectbox(
    #         label="ステータスを変更",
    #         options=list(TaskStatus), # Enum 全メンバー                                                                                                                            
    #         index=list(TaskStatus).index(task.status), # 現在のステータスをデフォルト選択
    #         format_func = lambda s:s.name, # 表示: "TODO", "IN_PROGRESS" ...
    #         # format_func = lambda s:STATUS_LABELS[s.name], # 表示: "TODO", "IN_PROGRESS" ...
    #         key=f"status_{task.id}")
    #     if new_status != task.status:
    #         try:
    #             ss["repo"].update_status(task.id, new_status)
    #             st.toast(f"'{task.title}'を{new_status.name}に変更しました")
    #             st.rerun()  # ページをリロードして変更を反映        
    #         except Exception as e:
    #             st.error(f"ステータスの変更に失敗しました: {e}")
        
    #     # Task.Proiority.HIGH -> "高" のように表示するために、PRIORITY_LABELS辞書を使用
    #     st.write(f"優先度: {PRIORITY_LABELS.get(task.priority, '不明')}")
    #     st.write(f"担当者: {task.assignee}")
    #     st.write(f"締め切り日: {task.deadline}")
    #     st.write(f"作成日: {task.created_at}")
    #     st.write(f"更新日: {task.updated_at}")
    #     st.markdown("---")
        
