import streamlit as st
import pandas as pd
import plotly.express as px
from reportlab.platypus import SimpleDocTemplate, Table

from models import CloudTask
from cloud_manager import CloudManager
from scheduler.fcfs import fcfs
from scheduler.sjf import sjf
from scheduler.priority import priority_schedule
from scheduler.rr import round_robin

st.set_page_config(page_title="Cloud Resource Manager", layout="wide")

st.markdown("""
<style>
.block-container {
    padding-top: 1rem;
}
[data-testid="stMetric"] {
    background: #111827;
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #334155;
}
</style>
""", unsafe_allow_html=True)

if "tasks" not in st.session_state:
    st.session_state.tasks = []

if "manager" not in st.session_state:
    st.session_state.manager = CloudManager()

if "gantt" not in st.session_state:
    st.session_state.gantt = []

manager = st.session_state.manager

# Sidebar
st.sidebar.title("☁ Control Panel")

task_id = st.sidebar.number_input("Task ID", 1, 999)
arrival = st.sidebar.number_input("Arrival", 0, 100)
burst = st.sidebar.number_input("Burst", 1, 100)
priority = st.sidebar.number_input("Priority", 1, 10)
cpu = st.sidebar.number_input("CPU Req", 1, 16)
ram = st.sidebar.number_input("RAM Req", 1, 32)

if st.sidebar.button("Add Task"):
    task = CloudTask(task_id, arrival, burst, priority, cpu, ram)
    st.session_state.tasks.append(task)
    st.sidebar.success("Task Added")

algo = st.sidebar.selectbox(
    "Algorithm",
    ["FCFS", "SJF", "Round Robin", "Priority"]
)

quantum = st.sidebar.number_input("Quantum (RR)", 1, 20, 2)

if st.sidebar.button("Run Scheduler"):
    tasks = st.session_state.tasks

    if algo == "FCFS":
        ordered, gantt = fcfs(tasks)

    elif algo == "SJF":
        ordered, gantt = sjf(tasks)

    elif algo == "Round Robin":
        ordered, gantt = round_robin(tasks, quantum)

    else:
        ordered, gantt = priority_schedule(tasks)

    st.session_state.gantt = gantt

    for task in ordered:
        manager.assign_task(task)

if st.sidebar.button("Reset"):
    st.session_state.tasks = []
    st.session_state.manager = CloudManager()
    st.session_state.gantt = []
    st.rerun()

st.title("☁ Cloud Resource Manager Dashboard")

total_cpu = sum(vm.total_cpu for vm in manager.vms)
used_cpu = sum(vm.used_cpu for vm in manager.vms)
cpu_percent = (used_cpu / total_cpu * 100) if total_cpu else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("🖥 Active VMs", len(manager.vms))
col2.metric("⚡ CPU Usage", f"{cpu_percent:.1f}%")
col3.metric("📦 Tasks", len(st.session_state.tasks))
col4.metric("⏳ Queue", len([t for t in st.session_state.tasks if "Waiting" in t.status]))

tab1, tab2, tab3, tab4 = st.tabs(
    ["Dashboard", "Tasks", "Analytics", "Reports"]
)

# Dashboard
with tab1:
    st.subheader("VM Status")
    cols = st.columns(len(manager.vms))

    for i, vm in enumerate(manager.vms):
        with cols[i]:
            st.markdown(f"### {vm.vm_id}")

            cpu_p = vm.used_cpu / vm.total_cpu
            ram_p = vm.used_ram / vm.total_ram

            st.write(f"CPU: {vm.used_cpu}/{vm.total_cpu}")
            st.progress(cpu_p)

            st.write(f"RAM: {vm.used_ram}/{vm.total_ram}")
            st.progress(ram_p)

    st.subheader("Logs")
    st.text_area("System Logs", "\n".join(manager.logs), height=250)

# Tasks
with tab2:
    st.subheader("Task Table")

    if st.session_state.tasks:
        data = []

        for t in st.session_state.tasks:
            data.append([
                t.task_id,
                t.arrival,
                t.burst,
                t.priority,
                t.cpu_req,
                t.ram_req,
                t.waiting_time,
                t.turnaround_time,
                t.status
            ])

        df = pd.DataFrame(
            data,
            columns=[
                "Task ID",
                "Arrival",
                "Burst",
                "Priority",
                "CPU",
                "RAM",
                "WT",
                "TAT",
                "Status"
            ]
        )

        st.dataframe(df, use_container_width=True)

        avg_wt = sum(t.waiting_time for t in st.session_state.tasks) / len(st.session_state.tasks)
        avg_tat = sum(t.turnaround_time for t in st.session_state.tasks) / len(st.session_state.tasks)

        c1, c2 = st.columns(2)
        c1.metric("Average Waiting Time", f"{avg_wt:.2f}")
        c2.metric("Average Turnaround Time", f"{avg_tat:.2f}")

# Analytics
with tab3:
    st.subheader("CPU Utilization")

    vm_df = pd.DataFrame({
        "VM": [vm.vm_id for vm in manager.vms],
        "CPU": [vm.used_cpu for vm in manager.vms]
    })

    fig = px.bar(vm_df, x="VM", y="CPU", title="CPU Load")
    st.plotly_chart(fig, use_container_width=True)

    if st.session_state.gantt:
        st.subheader("Gantt Chart")

        gantt_data = []
        for task_id, start, end in st.session_state.gantt:
            gantt_data.append({
                "Task": f"Task {task_id}",
                "Start": start,
                "Finish": end
            })

        gantt_df = pd.DataFrame(gantt_data)
        st.dataframe(gantt_df, use_container_width=True)

# Reports
with tab4:
    st.subheader("Reports")

    def export_excel():
        data = []
        for t in st.session_state.tasks:
            data.append({
                "Task ID": t.task_id,
                "Arrival": t.arrival,
                "Burst": t.burst,
                "Priority": t.priority,
                "CPU": t.cpu_req,
                "RAM": t.ram_req,
                "WT": t.waiting_time,
                "TAT": t.turnaround_time,
                "Status": t.status
            })

        df = pd.DataFrame(data)
        df.to_excel("reports/cloud_report.xlsx", index=False)

    def export_pdf():
        doc = SimpleDocTemplate("reports/cloud_report.pdf")
        data = [["Task", "WT", "TAT", "Status"]]

        for t in st.session_state.tasks:
            data.append([
                str(t.task_id),
                str(t.waiting_time),
                str(t.turnaround_time),
                t.status
            ])

        table = Table(data)
        doc.build([table])

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Export Excel"):
            export_excel()
            st.success("Saved in reports/cloud_report.xlsx")

    with col2:
        if st.button("Export PDF"):
            export_pdf()
            st.success("Saved in reports/cloud_report.pdf")
