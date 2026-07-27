import streamlit as st
import pandas as pd
from auth import require_login, show_sidebar_user_info
from db import run_query, run_action

require_login()
show_sidebar_user_info()
st.title("👨‍🎓 Student Management")

role = st.session_state["role"]

# --- View ---
if role == "student":
    sid = st.session_state["linked_id"]
    rows = run_query("SELECT * FROM students WHERE id = %s", (sid,))
    st.subheader("My Profile")
    st.dataframe(pd.DataFrame(rows), use_container_width=True)
else:
    st.subheader("All Students")
    search = st.text_input("Search by name or roll no.")
    if search:
        rows = run_query(
            "SELECT * FROM students WHERE name LIKE %s OR roll_no LIKE %s",
            (f"%{search}%", f"%{search}%"),
        )
    else:
        rows = run_query("SELECT * FROM students ORDER BY id DESC")
    st.dataframe(pd.DataFrame(rows), use_container_width=True)

# --- Admin-only: add / edit / delete ---
if role == "admin":
    st.divider()
    st.subheader("Add New Student")
    with st.form("add_student", clear_on_submit=True):
        c1, c2 = st.columns(2)
        roll_no = c1.text_input("Roll No")
        name = c2.text_input("Name")
        course = c1.text_input("Course")
        year = c2.number_input("Year", min_value=1, max_value=6, step=1)
        email = c1.text_input("Email")
        phone = c2.text_input("Phone")
        submitted = st.form_submit_button("Add Student")

        if submitted:
            if not roll_no or not name:
                st.error("Roll No and Name are required.")
            else:
                try:
                    run_action(
                        "INSERT INTO students (roll_no, name, course, year, email, phone) "
                        "VALUES (%s, %s, %s, %s, %s, %s)",
                        (roll_no, name, course, year, email, phone),
                    )
                    st.success(f"Added student {name}.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    st.divider()
    st.subheader("Delete a Student")
    all_students = run_query("SELECT id, name, roll_no FROM students ORDER BY name")
    if all_students:
        options = {f"{s['name']} ({s['roll_no']})": s["id"] for s in all_students}
        choice = st.selectbox("Select student to delete", list(options.keys()))
        if st.button("Delete Student", type="primary"):
            run_action("DELETE FROM students WHERE id = %s", (options[choice],))
            st.success("Student deleted.")
            st.rerun()
