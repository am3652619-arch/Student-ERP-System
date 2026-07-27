import streamlit as st
import pandas as pd
from auth import require_login, require_role, show_sidebar_user_info
from db import run_query, run_action

require_login()
show_sidebar_user_info()
st.title("📝 Exams & Marks")

role = st.session_state["role"]

if role == "student":
    sid = st.session_state["linked_id"]
    rows = run_query(
        """
        SELECT e.name AS exam, c.name AS course, e.max_marks, m.marks_obtained
        FROM marks m
        JOIN exams e ON m.exam_id = e.id
        JOIN courses c ON e.course_id = c.id
        WHERE m.student_id = %s ORDER BY e.exam_date DESC
        """,
        (sid,),
    )
    st.subheader("My Results")
    st.dataframe(pd.DataFrame(rows), use_container_width=True)
    st.stop()

require_role("admin", "faculty")

tab1, tab2 = st.tabs(["Create Exam", "Enter Marks"])

with tab1:
    courses = run_query("SELECT id, name, code FROM courses ORDER BY name")
    if not courses:
        st.info("No courses found yet.")
    else:
        course_options = {f"{c['name']} ({c['code']})": c["id"] for c in courses}
        with st.form("create_exam"):
            exam_name = st.text_input("Exam Name (e.g. Midterm, Final)")
            course_choice = st.selectbox("Course", list(course_options.keys()))
            exam_date = st.date_input("Exam Date")
            max_marks = st.number_input("Max Marks", min_value=1, value=100)
            submitted = st.form_submit_button("Create Exam")

            if submitted and exam_name:
                run_action(
                    "INSERT INTO exams (name, course_id, exam_date, max_marks) VALUES (%s, %s, %s, %s)",
                    (exam_name, course_options[course_choice], exam_date, max_marks),
                )
                st.success("Exam created.")
                st.rerun()

    st.divider()
    st.subheader("Existing Exams")
    exams_all = run_query(
        """
        SELECT e.id, e.name, c.name AS course, e.exam_date, e.max_marks
        FROM exams e JOIN courses c ON e.course_id = c.id
        ORDER BY e.exam_date DESC
        """
    )
    st.dataframe(pd.DataFrame(exams_all), use_container_width=True)

with tab2:
    exams = run_query(
        """
        SELECT e.id, e.name, c.name AS course, e.max_marks
        FROM exams e JOIN courses c ON e.course_id = c.id
        ORDER BY e.id DESC
        """
    )
    if not exams:
        st.info("Create an exam first.")
    else:
        exam_options = {f"{e['name']} - {e['course']}": e for e in exams}
        chosen = st.selectbox("Select Exam", list(exam_options.keys()))
        exam = exam_options[chosen]

        students = run_query("SELECT id, name, roll_no FROM students ORDER BY name")

        with st.form("marks_form"):
            marks_input = {}
            for s in students:
                marks_input[s["id"]] = st.number_input(
                    f"{s['name']} ({s['roll_no']}) — out of {exam['max_marks']}",
                    min_value=0.0,
                    max_value=float(exam["max_marks"]),
                    step=0.5,
                    key=f"marks_{s['id']}",
                )
            submitted = st.form_submit_button("Save Marks")

            if submitted:
                for student_id, marks in marks_input.items():
                    run_action(
                        """
                        INSERT INTO marks (exam_id, student_id, marks_obtained)
                        VALUES (%s, %s, %s)
                        ON DUPLICATE KEY UPDATE marks_obtained = VALUES(marks_obtained)
                        """,
                        (exam["id"], student_id, marks),
                    )
                st.success("Marks saved.")
