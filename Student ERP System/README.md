# College ERP (Streamlit + MySQL)

A role-based student ERP: **admin**, **faculty**, and **student** logins, with
Students, Attendance, Exams & Marks, Fees, and Faculty modules.

## 1. Install dependencies

```bash
pip install -r requirements.txt
```

## 2. Set up the database

Log into MySQL and run the schema:

```bash
mysql -u root -p < schema.sql
```

This creates the `college_erp` database and all tables (`users`, `students`,
`faculty`, `courses`, `attendance`, `exams`, `marks`, `fees`).

## 3. Configure credentials

Edit `.streamlit/secrets.toml` with your real MySQL host/user/password.

## 4. Create your first admin login

```bash
python seed_admin.py
```

You'll be prompted for a username, name, and password. This creates a
properly hashed (bcrypt) admin account — no plaintext passwords are stored.

## 5. Run the app

```bash
streamlit run app.py
```

Log in with the admin account you just created.

## 6. Add data

As admin:
- **Faculty page** → add faculty and courses first
- **Students page** → add students
- **Attendance / Exams & Marks / Fees** → use once students and courses exist

## Creating student/faculty logins

Currently only an `admin` row is auto-created. To let a specific student or
faculty member log in, insert a row into `users` linking to their
`students.id` or `faculty.id`, with a bcrypt-hashed password. The simplest
way is to adapt `seed_admin.py` — copy it, change `role` to `'student'` or
`'faculty'`, and pass in the correct `linked_id`. (Ask if you'd like this
scripted as a proper "Manage Logins" admin page — it's a natural next
feature to add.)

## Project structure

```
college_erp/
├── app.py                  # Login + dashboard
├── db.py                   # MySQL connection helpers
├── auth.py                 # Login/session/role logic
├── schema.sql               # Database schema
├── seed_admin.py            # Creates first admin user
├── requirements.txt
├── .streamlit/secrets.toml  # DB credentials (fill in your own)
└── pages/
    ├── 1_Students.py
    ├── 2_Attendance.py
    ├── 3_Exams_Marks.py
    ├── 4_Fees.py
    └── 5_Faculty.py
```

## Notes

- Passwords are hashed with `bcrypt` — never stored in plain text.
- Role-based access is enforced on every page via `auth.require_role(...)`.
- This is a solid foundation for a real deployment but for production use
  you'll also want: HTTPS, a proper reverse proxy, database backups, and
  input validation hardening beyond what's shown here.
