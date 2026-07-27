import streamlit as st
import pandas as pd
from auth import require_login, require_role, show_sidebar_user_info
from db import run_query, run_action

require_login()
show_sidebar_user_info()
require_role("admin", "faculty")
st.title("👨‍🏫 Faculty")

st.subheader("All Faculty")
rows = run_query("SELECT * FROM faculty ORDER BY name")
st.dataframe(pd.DataFrame(rows), use_container_width=True)

st.divider()
st.subheader("Courses & Assigned Faculty")
courses = run_query(
    """
    SELECT c.code, c.name AS course, c.credits, f.name AS faculty
    FROM courses c LEFT JOIN faculty f ON c.faculty_id = f.id
    ORDER BY c.name
    """
)
st.dataframe(pd.DataFrame(courses), use_container_width=True)

if st.session_state["role"] == "admin":
    st.divider()
    st.subheader("Add Faculty")
    with st.form("add_faculty", clear_on_submit=True):
        name = st.text_input("Name")
        dept = st.text_input("Department")
        email = st.text_input("Email")
        phone = st.text_input("Phone")
        submitted = st.form_submit_button("Add Faculty")

        if submitted and name:
            run_action(
                "INSERT INTO faculty (name, department, email, phone) VALUES (%s, %s, %s, %s)",
                (name, dept, email, phone),
            )
            st.success(f"Added faculty {name}.")
            st.rerun()

    st.divider()
    st.subheader("Add Course")
    faculty_list = run_query("SELECT id, name FROM faculty ORDER BY name")
    faculty_options = {"— none —": None}
    faculty_options.update({f["name"]: f["id"] for f in faculty_list})

    with st.form("add_course", clear_on_submit=True):
        code = st.text_input("Course Code (e.g. CS101)")
        cname = st.text_input("Course Name")
        credits = st.number_input("Credits", min_value=1, max_value=10, value=3)
        faculty_choice = st.selectbox("Assign Faculty", list(faculty_options.keys()))
        submitted = st.form_submit_button("Add Course")

        if submitted and code and cname:
            run_action(
                "INSERT INTO courses (code, name, credits, faculty_id) VALUES (%s, %s, %s, %s)",
                (code, cname, credits, faculty_options[faculty_choice]),
            )
            st.success(f"Added course {cname}.")
            st.rerun()
