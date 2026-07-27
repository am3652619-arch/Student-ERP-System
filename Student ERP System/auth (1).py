import bcrypt
import streamlit as st
from db import run_query


def login(username: str, password: str) -> bool:
    """Check credentials against the users table and populate session_state."""
    rows = run_query("SELECT * FROM users WHERE username = %s", (username,))
    if not rows:
        return False

    user = rows[0]
    stored_hash = user["password_hash"].encode("utf-8")

    if bcrypt.checkpw(password.encode("utf-8"), stored_hash):
        st.session_state["logged_in"] = True
        st.session_state["user_id"] = user["id"]
        st.session_state["username"] = user["username"]
        st.session_state["role"] = user["role"]
        st.session_state["linked_id"] = user["linked_id"]
        st.session_state["full_name"] = user["full_name"]
        return True
    return False


def logout():
    for key in ["logged_in", "user_id", "username", "role", "linked_id", "full_name"]:
        st.session_state.pop(key, None)


def is_logged_in() -> bool:
    return st.session_state.get("logged_in", False)


def require_login():
    """Call at the top of every page. Stops the page if not logged in."""
    if not is_logged_in():
        st.warning("Please log in from the main page first.")
        st.stop()


def require_role(*allowed_roles):
    """Call at the top of a page to restrict it to certain roles."""
    require_login()
    if st.session_state["role"] not in allowed_roles:
        st.error("You do not have permission to view this page.")
        st.stop()


def show_sidebar_user_info():
    if is_logged_in():
        st.sidebar.markdown(f"**{st.session_state['full_name']}**")
        st.sidebar.caption(f"Role: {st.session_state['role'].capitalize()}")
        if st.sidebar.button("Log out"):
            logout()
            st.rerun()
