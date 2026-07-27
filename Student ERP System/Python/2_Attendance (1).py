import datetime
import streamlit as st
import pandas as pd
from auth import require_login, require_role, show_sidebar_user_info
from db import run_query, run_action

require_login()
show_sidebar_user_info()
st.title("📅 Attendance")

role = st.session_state["role"]

if role == "student":
    sid = st.session_state["linked_id"]
    rows = run_query(
        """
        SELECT a.date, c.name AS course, a.status
        FROM attendance a JOIN courses c ON a.course_id = c.id
        WHERE a.student_id = %s ORDER BY a.date DESC
        """,
        (sid,),
    )
    st.subheader("My Attendance Record")
    st.dataframe(pd.DataFrame(rows), use_container_width=True)

else:
    require_role("admin", "faculty")
    courses = run_query("SELECT id, name, code FROM courses ORDER BY name")
    if not courses:
        st.info("No courses found. Add a course first (via database or an admin tool).")
        st.stop()

    course_options = {f"{c['name']} ({c['code']})": c["id"] for c in courses}
    selected_course = st.selectbox("Course", list(course_options.keys()))
    course_id = course_options[selected_course]
    date = st.date_input("Date", value=datetime.date.today())

    students = run_query("SELECT id, name, roll_no FROM students ORDER BY name")

    st.subheader("Mark Attendance")
    with st.form("attendance_form"):
        statuses = {}
        for s in students:
            statuses[s["id"]] = st.selectbox(
                f"{s['name']} ({s['roll_no']})",
                ["Present", "Absent"],
                key=f"att_{s['id']}",
            )
        submitted = st.form_submit_button("Save Attendance")

        if submitted:
            for student_id, status in statuses.items():
                run_action(
                    """
                    INSERT INTO attendance (student_id, course_id, date, status)
                    VALUES (%s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE status = VALUES(status)
                    """,
                    (student_id, course_id, date, status),
                )
            st.success("Attendance saved.")

    st.divider()
    st.subheader("Attendance Records for This Course")
    records = run_query(
        """
        SELECT s.name, s.roll_no, a.date, a.status
        FROM attendance a JOIN students s ON a.student_id = s.id
        WHERE a.course_id = %s ORDER BY a.date DESC
        """,
        (course_id,),
    )
    st.dataframe(pd.DataFrame(records), use_container_width=True)
