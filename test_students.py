"""Unit tests for student profiles.

Run all tests with: python3 -m unittest -v
"""

import unittest

import auth
import database
import students


class TestStudents(unittest.TestCase):
    def setUp(self):
        self.conn = database.connect(":memory:")
        database.init_db(self.conn)

    def test_add_student_creates_account_and_profile(self):
        student_id = students.add_student(
            self.conn,
            "newbie",
            "Welcome@1",
            "New Student",
            "Data Science",
            "new@college.example",
        )
        profile = students.get_student(self.conn, student_id)
        self.assertEqual(profile["full_name"], "New Student")
        self.assertEqual(profile["course"], "Data Science")
        self.assertIsNotNone(
            auth.authenticate(self.conn, "newbie", "Welcome@1")
        )

    def test_bad_email_is_rejected_and_nothing_is_saved(self):
        with self.assertRaises(ValueError):
            students.add_student(
                self.conn,
                "newbie",
                "Welcome@1",
                "New Student",
                "CS",
                "not-an-email",
            )
        self.assertEqual(
            self.conn.execute("SELECT COUNT(*) FROM users").fetchone()[0], 0
        )

    def test_duplicate_username_leaves_no_half_created_student(self):
        students.add_student(
            self.conn, "dup", "Welcome@1", "First", "CS", "a@college.example"
        )
        with self.assertRaises(ValueError):
            students.add_student(
                self.conn,
                "dup",
                "Welcome@1",
                "Second",
                "CS",
                "b@college.example",
            )
        self.assertEqual(len(students.list_students(self.conn)), 1)

    def test_update_profile_changes_only_given_fields(self):
        student_id = students.add_student(
            self.conn,
            "up",
            "Welcome@1",
            "Up Student",
            "CS",
            "up@college.example",
        )
        students.update_profile(
            self.conn, student_id, course="Software Engineering"
        )
        profile = students.get_student(self.conn, student_id)
        self.assertEqual(profile["course"], "Software Engineering")
        self.assertEqual(profile["email"], "up@college.example")

    def test_update_unknown_student_is_rejected(self):
        with self.assertRaises(ValueError):
            students.update_profile(self.conn, 999, course="CS")


if __name__ == "__main__":
    unittest.main()
