import streamlit as st
import pandas as pd
from streamlit import session_state as ss
from domain.models import Task, TaskId
from domain.enums import TaskStatus, Priority
from domain.repository import InMemoryTaskRepository
from schemas.forms import TaskCreateForm
from datetime import date
from pydantic import ValidationError
import plotly.express as px


tasks = ss["repo"].list_tasks()    
st.title("ダッシュボード")

 # 0件のとき早期リターン                                                                                                          
if not tasks:   
    st.info("タスクがまだありません")                                                                                            
    st.stop()
                                                                                                                                
total   = len(tasks)
done    = [task for task in tasks if task.status == TaskStatus.DONE]  # TaskStatus.DONE のタスク数
overdue = [task for task in tasks if task.status != TaskStatus.DONE and task.deadline < date.today()]  # deadline が今日より前 かつ 完了していないタスク数                                                               
                                                                                                                                
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("総タスク数",  total)
with col2:
    st.metric("完了数", len(done))
with col3:
    st.metric("期限超過数", len(overdue))
# col1.metric("総タスク数",  total)
# col2.metric("完了数", len(done))
# col3.metric("期限超過数", len(overdue))

st.metric(label="総タスク数", value=len(ss["repo"].list_tasks()))
# plotlyで進捗グラフ（ステータス別・優先度別の円グラフ、期限カレンダー

status_counts = {s.name: sum(1 for t in tasks if t.status == s) for s in TaskStatus}
st.write(f"### タスクのステータス分布, {status_counts}")
fig = px.pie(
    names=list(status_counts.keys()),
    values=list(status_counts.values()),
    title="タスクのステータス分布"
)
st.plotly_chart(fig)

priority_counts = {p.name:sum(1 for t in tasks if t.priority == p) for p in Priority}

st.write(f"### タスクの優先度分布, {priority_counts}")
fig_bar = px.bar(
    x = list(priority_counts.keys()),
    y = list(priority_counts.values()),
    title="タスクの優先度分布",
    labels={"x": "優先度", "y": "タスク数"},
)
st.plotly_chart(fig_bar)

# 直近期限りスト
from datetime import timedelta
today = date.today()
upcoming = [
    t for t in tasks
    if t.status != TaskStatus.DONE
    and t.deadline <= today + timedelta(days=4)
    and t.deadline is not None
]

upcoming_sorted = sorted(upcoming, key=lambda t: t.deadline)[:5]  # 締め切りが近い順にソートして上位5件を表示
st.subheader("直近の締め切りタスク")

if upcoming_sorted:
    st.dataframe([{
        "タイトル": t.title,
        "締め切り日": t.deadline,
        "優先度": t.priority.name,
        "ステータス": t.status.name,
        "担当者": t.assignee
    } for t in upcoming_sorted])
    
    
# 