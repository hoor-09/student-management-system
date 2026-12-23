"""Application logic: student profiles."""

import re

import auth

EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")

_SELECT = """SELECT s.student_id, s.user_id, u.username, u.full_name,
                    s.course, s.email
             FROM students s JOIN users u ON u.user_id = s.user_id"""


def list_students(conn):
    """Return every student profile, ordered by student id."""
    return conn.execute(_SELECT + " ORDER BY s.student_id").fetchall()


def get_student(conn, student_id):
    """Return one student profile by student id, or None."""
    return conn.execute(
        _SELECT + " WHERE s.student_id = ?", (student_id,)
    ).fetchone()


def get_student_by_user(conn, user_id):
    """Return the student profile that belongs to a user account, or None."""
    return conn.execute(
        _SELECT + " WHERE s.user_id = ?", (user_id,)
    ).fetchone()


def is_valid_email(email):
    """Return True if the text looks like name@domain.tld."""
    return isinstance(email, str) and bool(
        EMAIL_PATTERN.fullmatch(email.strip())
    )


def _clean_course(course):
    """Return the course without extra spaces, or raise ValueError."""
    if not isinstance(course, str) or not course.strip():
        raise ValueError("Course cannot be empty.")
    return course.strip()


def _clean_email(email):
    """Return the email without extra spaces, or raise ValueError."""
    if not is_valid_email(email):
        raise ValueError("Please enter a valid email address.")
    return email.strip()


def add_student(conn, username, password, full_name, course, email):
    """Create a student account and profile together. Return the student id."""
    if not isinstance(full_name, str) or not full_name.strip():
        raise ValueError("Full name cannot be empty.")
    course = _clean_course(course)
    email = _clean_email(email)
    try:
        user_id = auth.create_user(
            conn, username, password, "student", full_name, commit=False
        )
        cursor = conn.execute(
            "INSERT INTO students (user_id, course, email) VALUES (?, ?, ?)",
            (user_id, course, email),
        )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return cursor.lastrowid


def update_profile(conn, student_id, course=None, email=None):
    """Change a student's course and/or email.

    Values left as None are not changed. Both values are checked before
    anything is saved, so a bad value never leaves a half-finished update.
    """
    if get_student(conn, student_id) is None:
        raise ValueError("Student not found.")
    if course is not None:
        course = _clean_course(course)
    if email is not None:
        email = _clean_email(email)
    if course is not None:
        conn.execute(
            "UPDATE students SET course = ? WHERE student_id = ?",
            (course, student_id),
        )
    if email is not None:
        conn.execute(
            "UPDATE students SET email = ? WHERE student_id = ?",
            (email, student_id),
        )
    conn.commit()
