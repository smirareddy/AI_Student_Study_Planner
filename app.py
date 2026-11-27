
import streamlit as st
import json
import os
from datetime import date, datetime

# -------------------------------
# PAGE CONFIGURATION
# -------------------------------

st.set_page_config(
    page_title="AI Student Study Planner",
    page_icon="📚",
    layout="wide"
)

# -------------------------------
# DATA STORAGE
# -------------------------------

FILE_NAME = "study_data.json"


def load_tasks():
    if os.path.exists(FILE_NAME):
        try:
            with open(FILE_NAME, "r") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            return []
    return []


def save_tasks():
    with open(FILE_NAME, "w") as file:
        json.dump(st.session_state.tasks, file, indent=4)


if "tasks" not in st.session_state:
    st.session_state.tasks = load_tasks()


# -------------------------------
# APPLICATION TITLE
# -------------------------------

st.title("📚 AI Student Study Planner")
st.write("Plan your studies smartly, manage your time and achieve your goals!")

st.divider()

# -------------------------------
# STUDENT INFORMATION
# -------------------------------

st.header("👩‍🎓 Student Information")

student_name = st.text_input(
    "Enter your name",
    placeholder="Enter student name"
)

col1, col2 = st.columns(2)

with col1:
    study_hours = st.number_input(
        "Available study hours per day",
        min_value=1,
        max_value=16,
        value=4
    )

with col2:
    exam_date = st.date_input(
        "Next examination date",
        value=date.today()
    )

st.divider()

# -------------------------------
# ADD STUDY TASK
# -------------------------------

st.header("➕ Add Study Tasks")

with st.form("task_form"):

    subject = st.text_input(
        "Subject name",
        placeholder="Example: Python"
    )

    task_name = st.text_input(
        "Task or topic",
        placeholder="Example: Learn Functions"
    )

    col3, col4, col5 = st.columns(3)

    with col3:
        priority = st.selectbox(
            "Priority",
            ["High", "Medium", "Low"]
        )

    with col4:
        deadline = st.date_input(
            "Task deadline",
            value=date.today()
        )

    with col5:
        hours = st.number_input(
            "Estimated study hours",
            min_value=0.5,
            max_value=20.0,
            value=1.0,
            step=0.5
        )

    submit = st.form_submit_button(
        "Add Task",
        use_container_width=True
    )

    if submit:
        if subject.strip() and task_name.strip():

            new_task = {
                "subject": subject.strip(),
                "task": task_name.strip(),
                "priority": priority,
                "deadline": deadline.isoformat(),
                "hours": hours,
                "completed": False
            }

            st.session_state.tasks.append(new_task)
            save_tasks()

            st.success("Task added successfully!")
            st.rerun()

        else:
            st.error("Please enter both subject and task name.")

st.divider()

# -------------------------------
# TASK MANAGEMENT
# -------------------------------

st.header("📋 My Study Tasks")

if not st.session_state.tasks:

    st.info("No tasks added yet. Add your first study task!")

else:

    for index, task in enumerate(st.session_state.tasks):

        col1, col2 = st.columns([5, 1])

        with col1:
            status = "✅ Completed" if task["completed"] else "⏳ Pending"

            st.write(f"**{task['subject']} - {task['task']}**")
            st.write(
                f"Priority: {task['priority']} | "
                f"Deadline: {task['deadline']} | "
                f"Study Hours: {task['hours']}"
            )
            st.caption(status)

        with col2:
            if not task["completed"]:
                if st.button("Complete", key=f"complete_{index}"):
                    st.session_state.tasks[index]["completed"] = True
                    save_tasks()
                    st.rerun()
            else:
                if st.button("Undo", key=f"undo_{index}"):
                    st.session_state.tasks[index]["completed"] = False
                    save_tasks()
                    st.rerun()

            if st.button("Delete", key=f"delete_{index}"):
                st.session_state.tasks.pop(index)
                save_tasks()
                st.rerun()

        st.divider()

# -------------------------------
# PROGRESS TRACKER
# -------------------------------

st.header("📊 Study Progress")

total_tasks = len(st.session_state.tasks)

completed_tasks = sum(
    1 for task in st.session_state.tasks
    if task["completed"]
)

pending_tasks = total_tasks - completed_tasks

progress = (
    completed_tasks / total_tasks
    if total_tasks > 0 else 0
)

col6, col7, col8 = st.columns(3)

col6.metric("Total Tasks", total_tasks)
col7.metric("Completed Tasks", completed_tasks)
col8.metric("Pending Tasks", pending_tasks)

st.progress(progress)

st.write(f"**Overall Completion: {progress * 100:.1f}%**")

st.divider()

# -------------------------------
# SMART STUDY PLAN GENERATOR
# -------------------------------

st.header("🤖 Generate Your Smart Study Plan")

st.write(
    "The planner recommends which tasks you should study first "
    "based on priority, deadlines and available time."
)

if st.button("Generate My Study Plan", use_container_width=True):

    pending = [
        task for task in st.session_state.tasks
        if not task["completed"]
    ]

    if not pending:

        st.warning("Please add some pending tasks first.")

    else:

        priority_order = {
            "High": 0,
            "Medium": 1,
            "Low": 2
        }

        pending.sort(
            key=lambda task: (
                priority_order[task["priority"]],
                task["deadline"]
            )
        )

        remaining_hours = float(study_hours)
        selected_tasks = []

        for task in pending:

            task_hours = float(task["hours"])

            if remaining_hours <= 0:
                break

            allocated_hours = min(
                task_hours,
                remaining_hours
            )

            selected_tasks.append(
                (task, allocated_hours)
            )

            remaining_hours -= allocated_hours

        st.success("Your personalized study plan is ready!")

        for number, (task, allocated) in enumerate(
            selected_tasks, start=1
        ):

            st.write(
                f"**{number}. {task['subject']} - {task['task']}**"
            )

            st.write(
                f"Study for {allocated:g} hour(s) | "
                f"Priority: {task['priority']}"
            )

        if not selected_tasks:
            st.warning("No tasks could be added to today's plan.")

        if remaining_hours > 0:
            st.info(
                f"You have {remaining_hours:g} study hour(s) remaining."
            )

# -------------------------------
# AI STUDY SUGGESTIONS
# -------------------------------

st.divider()

st.header("💡 Smart Study Suggestions")

if st.session_state.tasks:

    pending = [
        task for task in st.session_state.tasks
        if not task["completed"]
    ]

    today = date.today()

    overdue = [
        task for task in pending
        if date.fromisoformat(task["deadline"]) < today
    ]

    due_soon = [
        task for task in pending
        if 0 <= (
            date.fromisoformat(task["deadline"]) - today
        ).days <= 2
    ]

    high_priority = [
        task for task in pending
        if task["priority"] == "High"
    ]

    if overdue:
        st.warning(
            f"You have {len(overdue)} overdue task(s). "
            "Complete these as soon as possible!"
        )

    if due_soon:
        st.info(
            f"{len(due_soon)} task(s) have deadlines within "
            "the next two days. Give them extra attention."
        )

    if high_priority:
        st.write(
            f"🔥 You have {len(high_priority)} high-priority "
            "task(s). Focus on these first."
        )

    if not pending:
        st.success(
            "Excellent! All your study tasks are completed. "
            "Keep up the good work!"
        )

    elif not overdue and not due_soon:
        st.success(
            "You are on track! Continue following your study schedule."
        )

else:
    st.info("Add study tasks to receive personalized suggestions.")

# -------------------------------
# EXAM COUNTDOWN
# -------------------------------

st.divider()

st.header("📅 Exam Countdown")

days_left = (exam_date - date.today()).days

if days_left > 0:
    st.write(f"🎯 Your examination is in **{days_left} days**.")

elif days_left == 0:
    st.warning("Your examination is today! All the best!")

else:
    st.write("Your selected examination date has passed.")

# -------------------------------
# FOOTER
# -------------------------------

st.divider()

st.markdown(
    "<center>Made with ❤️ using Python and Streamlit</center>",
    unsafe_allow_html=True
)
