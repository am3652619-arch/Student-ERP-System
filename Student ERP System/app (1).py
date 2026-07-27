import streamlit as st
from auth import login, is_logged_in, show_sidebar_user_info
from db import run_query

st.set_page_config(page_title="College ERP", page_icon="🎓", layout="wide")

if not is_logged_in():
    st.title("🎓 College ERP — Login")

    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log in")

        if submitted:
            if login(username, password):
                st.success("Logged in successfully.")
                st.rerun()
            else:
                st.error("Invalid username or password.")

    st.stop()

# --- Logged in: show dashboard ---
show_sidebar_user_info()
st.title("🎓 College ERP Dashboard")
st.write(f"Welcome, **{st.session_state['full_name']}**! Use the sidebar to navigate.")

role = st.session_state["role"]
col1, col2, col3, col4 = st.columns(4)

if role in ("admin", "faculty"):
    student_count = run_query("SELECT COUNT(*) AS c FROM students")[0]["c"]
    faculty_count = run_query("SELECT COUNT(*) AS c FROM faculty")[0]["c"]
    course_count = run_query("SELECT COUNT(*) AS c FROM courses")[0]["c"]
    pending_fees = run_query(
        "SELECT COUNT(*) AS c FROM fees WHERE status != 'Paid'"
    )[0]["c"]

    col1.metric("Students", student_count)
    col2.metric("Faculty", faculty_count)
    col3.metric("Courses", course_count)
    col4.metric("Pending Fee Records", pending_fees)
else:
    # student view
    sid = st.session_state["linked_id"]
    attendance_pct = run_query(
        """
        SELECT ROUND(100 * SUM(status='Present') / COUNT(*), 1) AS pct
        FROM attendance WHERE student_id = %s
        """,
        (sid,),
    )
    pct = attendance_pct[0]["pct"] if attendance_pct and attendance_pct[0]["pct"] is not None else 0
    fee_row = run_query(
        "SELECT total_amount, paid_amount, status FROM fees WHERE student_id = %s",
        (sid,),
    )

    col1.metric("Attendance %", f"{pct}%")
    if fee_row:
        col2.metric("Fee Status", fee_row[0]["status"])
        col3.metric("Balance Due", f"₹{fee_row[0]['total_amount'] - fee_row[0]['paid_amount']:.2f}")

st.divider()
st.caption("Use the pages in the sidebar: Students, Attendance, Exams & Marks, Fees, Faculty.")
