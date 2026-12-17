"""Application logic: student profiles."""
import auth

_SELECT = """SELECT s.student_id, s.user_id, u.username, u.full_name, s.course, s.email
             FROM students s JOIN users u ON u.user_id = s.user_id"""


def list_students(conn):
    """Return every student profile, ordered by student id."""
    return conn.execute(_SELECT + " ORDER BY s.student_id").fetchall()


def get_student(conn, student_id):
    """Return one student profile by student id, or None."""
    return conn.execute(_SELECT + " WHERE s.student_id = ?", (student_id,)).fetchone()


def get_student_by_user(conn, user_id):
    """Return the student profile that belongs to a user account, or None."""
    return conn.execute(_SELECT + " WHERE s.user_id = ?", (user_id,)).fetchone()


def add_student(conn, username, password, full_name, course, email):
    """Create a student account and profile together. Return the new student id."""
    if not full_name.strip():
        raise ValueError("Full name cannot be empty.")
    if not course.strip():
        raise ValueError("Course cannot be empty.")
    if "@" not in email or "." not in email:
        raise ValueError("Please enter a valid email address.")
    try:
        user_id = auth.create_user(conn, username, password, "student", full_name, commit=False)
        cursor = conn.execute("INSERT INTO students (user_id, course, email) VALUES (?, ?, ?)",
                              (user_id, course.strip(), email.strip()))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return cursor.lastrowid


def update_profile(conn, student_id, course=None, email=None):
    """Change a student's course and/or email. Values left as None are not changed."""
    if get_student(conn, student_id) is None:
        raise ValueError("Student not found.")
    if course is not None:
        if not course.strip():
            raise ValueError("Course cannot be empty.")
        conn.execute("UPDATE students SET course = ? WHERE student_id = ?", (course.strip(), student_id))
    if email is not None:
        if "@" not in email or "." not in email:
            raise ValueError("Please enter a valid email address.")
        conn.execute("UPDATE students SET email = ? WHERE student_id = ?", (email.strip(), student_id))
    conn.commit()