"""
Run this once after creating the database from schema.sql to create the
first admin login.

    python seed_admin.py

It will prompt for a username, full name, and password, then insert an
admin row into the users table with a properly bcrypt-hashed password.
"""
import getpass
import bcrypt
from db import get_connection


def main():
    print("=== Create Admin User ===")
    username = input("Username: ").strip()
    full_name = input("Full name: ").strip()
    password = getpass.getpass("Password: ")
    confirm = getpass.getpass("Confirm password: ")

    if password != confirm:
        print("Passwords do not match. Aborting.")
        return

    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash, role, linked_id, full_name) "
            "VALUES (%s, %s, 'admin', NULL, %s)",
            (username, password_hash, full_name),
        )
        conn.commit()
        print(f"Admin user '{username}' created successfully.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    main()
