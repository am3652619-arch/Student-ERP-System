import streamlit as st
import pandas as pd
from auth import require_login, require_role, show_sidebar_user_info
from db import run_query, run_action

require_login()
show_sidebar_user_info()
st.title("💰 Fees")

role = st.session_state["role"]

if role == "student":
    sid = st.session_state["linked_id"]
    rows = run_query("SELECT * FROM fees WHERE student_id = %s", (sid,))
    st.subheader("My Fee Status")
    if rows:
        r = rows[0]
        c1, c2, c3 = st.columns(3)
        c1.metric("Total", f"₹{r['total_amount']:.2f}")
        c2.metric("Paid", f"₹{r['paid_amount']:.2f}")
        c3.metric("Balance", f"₹{r['total_amount'] - r['paid_amount']:.2f}")
        st.write(f"Status: **{r['status']}**  |  Due: {r['due_date']}")
    else:
        st.info("No fee record found.")
    st.stop()

require_role("admin", "faculty")

st.subheader("All Fee Records")
records = run_query(
    """
    SELECT f.id, s.name, s.roll_no, f.total_amount, f.paid_amount,
           (f.total_amount - f.paid_amount) AS balance, f.due_date, f.status
    FROM fees f JOIN students s ON f.student_id = s.id
    ORDER BY f.status, f.due_date
    """
)
st.dataframe(pd.DataFrame(records), use_container_width=True)

if role == "admin":
    st.divider()
    st.subheader("Create Fee Record")
    students = run_query("SELECT id, name, roll_no FROM students ORDER BY name")
    if students:
        student_options = {f"{s['name']} ({s['roll_no']})": s["id"] for s in students}
        with st.form("create_fee"):
            student_choice = st.selectbox("Student", list(student_options.keys()))
            total = st.number_input("Total Amount", min_value=0.0, step=100.0)
            due_date = st.date_input("Due Date")
            submitted = st.form_submit_button("Create Record")

            if submitted:
                run_action(
                    "INSERT INTO fees (student_id, total_amount, paid_amount, due_date, status) "
                    "VALUES (%s, %s, 0, %s, 'Pending')",
                    (student_options[student_choice], total, due_date),
                )
                st.success("Fee record created.")
                st.rerun()

    st.divider()
    st.subheader("Record a Payment")
    if records:
        fee_options = {f"{r['name']} ({r['roll_no']}) — balance ₹{r['balance']:.2f}": r for r in records}
        chosen = st.selectbox("Select fee record", list(fee_options.keys()))
        fee = fee_options[chosen]
        payment = st.number_input("Payment Amount", min_value=0.0, max_value=float(fee["balance"]), step=100.0)

        if st.button("Record Payment"):
            new_paid = float(fee["paid_amount"]) + payment
            new_status = "Paid" if new_paid >= float(fee["total_amount"]) else "Partial"
            run_action(
                "UPDATE fees SET paid_amount = %s, status = %s WHERE id = %s",
                (new_paid, new_status, fee["id"]),
            )
            st.success("Payment recorded.")
            st.rerun()
