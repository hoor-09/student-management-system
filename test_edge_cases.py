"""Edge-case tests: normal, boundary and invalid input.

Run all tests with: python3 -m unittest -v
"""

import contextlib
import io
import unittest
from unittest import mock

import auth
import database
import main
import students


def new_db():
    """Return an empty in-memory database with the tables created."""
    conn = database.connect(":memory:")
    database.init_db(conn)
    return conn


def add_demo_student(conn, username="bob", email="bob@college.example"):
    """Add one student and return the student id."""
    return students.add_student(
        conn, username, "Secret@1", "Bob Test", "Computer Science", email
    )


def run_quietly(function, *args, **kwargs):
    """Call a function, hide what it prints, return (result, printed)."""
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        result = function(*args, **kwargs)
    return result, output.getvalue()


class TestNormalCases(unittest.TestCase):
    """Typical, valid input."""

    def setUp(self):
        self.conn = new_db()

    def test_valid_email_is_accepted(self):
        self.assertTrue(students.is_valid_email("sara@college.example"))

    def test_update_both_course_and_email(self):
        student_id = add_demo_student(self.conn)
        students.update_profile(
            self.conn, student_id, course="Data Science", email="new@x.com"
        )
        profile = students.get_student(self.conn, student_id)
        self.assertEqual(profile["course"], "Data Science")
        self.assertEqual(profile["email"], "new@x.com")

    def test_ask_student_returns_the_chosen_student(self):
        student_id = add_demo_student(self.conn)
        with mock.patch("builtins.input", return_value=str(student_id)):
            student, _ = run_quietly(main.ask_student, self.conn)
        self.assertEqual(student["student_id"], student_id)

    def test_every_valid_role_can_be_created(self):
        for number, role in enumerate(auth.VALID_ROLES):
            user_id = auth.create_user(
                self.conn, f"user{number}", "Secret@1", role, "Test User"
            )
            self.assertGreater(user_id, 0)


class TestBoundaryCases(unittest.TestCase):
    """Values on or just beyond the edge of what is allowed."""

    def setUp(self):
        self.conn = new_db()

    def test_password_length_boundary(self):
        too_short = "a" * (auth.MIN_PASSWORD_LENGTH - 1)
        just_long_enough = "a" * auth.MIN_PASSWORD_LENGTH
        with self.assertRaises(ValueError):
            auth.create_user(self.conn, "u1", too_short, "student", "U One")
        user_id = auth.create_user(
            self.conn, "u2", just_long_enough, "student", "U Two"
        )
        self.assertGreater(user_id, 0)

    def test_smallest_valid_email(self):
        self.assertTrue(students.is_valid_email("a@b.c"))

    def test_email_missing_one_part_is_rejected(self):
        for email in ("@b.c", "a@.c", "a@b.", "a@b"):
            with self.subTest(email=email):
                self.assertFalse(students.is_valid_email(email))

    def test_student_id_zero_is_not_found(self):
        with mock.patch("builtins.input", return_value="0"):
            student, text = run_quietly(main.ask_student, self.conn)
        self.assertIsNone(student)
        self.assertIn("not found", text)


class TestInvalidInput(unittest.TestCase):
    """Bad input must give a clear message, never a crash."""

    def setUp(self):
        self.conn = new_db()

    def test_unknown_role_gets_a_clear_error(self):
        with self.assertRaises(ValueError) as context:
            auth.create_user(self.conn, "zed", "Secret@1", "wizard", "Zed")
        self.assertIn("Role must be", str(context.exception))
        self.assertNotIn("already taken", str(context.exception))

    def test_missing_username_or_name_is_rejected(self):
        with self.assertRaises(ValueError):
            auth.create_user(self.conn, None, "Secret@1", "student", "No Name")
        with self.assertRaises(ValueError):
            auth.create_user(self.conn, "someone", "Secret@1", "student", " ")

    def test_weak_emails_are_rejected(self):
        for email in ("@.", "a b@c.com", "no-at.com", "", None):
            with self.subTest(email=email):
                with self.assertRaises(ValueError):
                    add_demo_student(self.conn, email=email)

    def test_failed_update_changes_nothing(self):
        student_id = add_demo_student(self.conn)
        with self.assertRaises(ValueError):
            students.update_profile(
                self.conn, student_id, course="Changed", email="bad"
            )
        # A later save on the same connection must not make it stick.
        self.conn.commit()
        profile = students.get_student(self.conn, student_id)
        self.assertEqual(profile["course"], "Computer Science")

    def test_non_numeric_student_id_does_not_crash(self):
        for text in ("abc", "1.5", "-1", "\u00b2"):
            with self.subTest(text=text):
                with mock.patch("builtins.input", return_value=text):
                    student, _ = run_quietly(main.ask_student, self.conn)
                self.assertIsNone(student)

    def test_failed_report_export_is_reported_not_raised(self):
        add_demo_student(self.conn)
        missing_folder = "/this/folder/does/not/exist/report.csv"
        with mock.patch("builtins.input", return_value="y"):
            with mock.patch.object(main, "REPORT_FILE", missing_folder):
                _, text = run_quietly(main.show_class_report, self.conn)
        self.assertIn("Could not save the report", text)

    def test_student_without_a_profile_gets_a_message(self):
        user_id = auth.create_user(
            self.conn, "orphan", "Secret@1", "student", "No Profile"
        )
        user = self.conn.execute(
            "SELECT * FROM users WHERE user_id = ?", (user_id,)
        ).fetchone()
        # "3" is Logout, so older code that shows the menu still exits.
        with mock.patch("builtins.input", return_value="3"):
            _, text = run_quietly(main.student_menu, self.conn, user)
        self.assertIn("No student profile", text)

    def test_closed_input_at_login_exits_cleanly(self):
        with mock.patch("builtins.input", side_effect=EOFError):
            code, text = run_quietly(main.main, ":memory:")
        self.assertEqual(code, 0)
        self.assertIn("Goodbye", text)


if __name__ == "__main__":
    unittest.main()
