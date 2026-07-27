import mysql.connector
import streamlit as st


def get_connection():
    """Returns a new MySQL connection using credentials from secrets.toml."""
    return mysql.connector.connect(
        host=st.secrets["db_host"],
        user=st.secrets["db_user"],
        password=st.secrets["db_password"],
        database=st.secrets["db_name"],
        port=st.secrets.get("db_port", 3306),
    )


def run_query(query, params=None, fetch=True):
    """Run a SELECT query and return a list of dict rows."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(query, params or ())
    result = cursor.fetchall() if fetch else None
    cursor.close()
    conn.close()
    return result


def run_action(query, params=None):
    """Run an INSERT / UPDATE / DELETE query and commit."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(query, params or ())
    conn.commit()
    last_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return last_id
