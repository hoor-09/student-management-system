"""Demo accounts and marks, so the prototype can be tried straight away."""

import auth

SUBJECTS = ("Maths", "Programming", "Databases")

DEMO_STUDENTS = [
    ("aisha", "Aisha Khan", "Computer Science", (78, 85, 72)),
    ("omar", "Omar Hassan", "Software Engineering", (45, 52, 48)),
    ("layla", "Layla Ahmed", "Data Science", (92, 88, 95)),
    ("yusuf", "Yusuf Ali", "Computer Science", (60, 55, 58)),
    ("mariam", "Mariam Saleh", "Software Engineering", (35, 40, 42)),
    ("khalid", "Khalid Nasser", "Data Science", (67, 71, 64)),
]


def seed_demo_data(conn):
    """Create the demo data once.

    Return True if it was created, False if data already exists.
    """
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] > 0:
        return False
    auth.create_user(conn, "admin", "Admin@123", "admin", "Mona Rahman")
    lecturer_id = auth.create_user(
        conn, "lecturer1", "Lecturer@123", "lecturer", "Dr. Nadia Farouk"
    )
    auth.create_user(
        conn, "lecturer2", "Lecturer@123", "lecturer", "Mr. Imran Sheikh"
    )
    for username, full_name, course, marks in DEMO_STUDENTS:
        user_id = auth.create_user(
            conn, username, "Student@123", "student", full_name
        )
        cursor = conn.execute(
            "INSERT INTO students (user_id, course, email) VALUES (?, ?, ?)",
            (user_id, course, f"{username}@college.example"),
        )
        for subject, mark in zip(SUBJECTS, marks):
            conn.execute(
                "INSERT INTO grades "
                "(student_id, subject, mark, recorded_by) "
                "VALUES (?, ?, ?, ?)",
                (cursor.lastrowid, subject, mark, lecturer_id),
            )
    conn.commit()
    return True
