"""Unit tests for grades. Run all tests with: python3 -m unittest -v"""

import unittest

import auth
import database
import grades


def new_db_with_student():
    """Return (connection, student_id, lecturer_user_id), in memory."""
    conn = database.connect(":memory:")
    database.init_db(conn)
    lecturer = auth.create_user(
        conn, "lect", "Lecturer@1", "lecturer", "Test Lecturer"
    )
    user = auth.create_user(
        conn, "stu", "Student@1", "student", "Test Student"
    )
    student = conn.execute(
        "INSERT INTO students (user_id, course, email) "
        "VALUES (?, 'CS', 'stu@college.example')",
        (user,),
    ).lastrowid
    conn.commit()
    return conn, student, lecturer


class TestGrades(unittest.TestCase):
    def setUp(self):
        self.conn, self.student, self.lecturer = new_db_with_student()

    def test_save_and_read_a_grade(self):
        grades.set_grade(self.conn, self.student, "maths", "70", self.lecturer)
        rows = grades.get_grades(self.conn, self.student)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["subject"], "Maths")  # tidied to title case
        self.assertEqual(rows[0]["mark"], 70)

    def test_saving_again_updates_instead_of_duplicating(self):
        grades.set_grade(self.conn, self.student, "Maths", 60, self.lecturer)
        grades.set_grade(self.conn, self.student, "maths", 80, self.lecturer)
        rows = grades.get_grades(self.conn, self.student)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["mark"], 80)

    def test_invalid_marks_are_rejected(self):
        for bad in (-1, 101, "abc", ""):
            with self.assertRaises(ValueError):
                grades.set_grade(
                    self.conn, self.student, "Maths", bad, self.lecturer
                )

    def test_unknown_student_is_rejected(self):
        with self.assertRaises(ValueError):
            grades.set_grade(self.conn, 999, "Maths", 50, self.lecturer)

    def test_average_and_pass_mark_boundary(self):
        self.assertEqual(grades.calculate_average([40, 60]), 50)
        self.assertEqual(grades.determine_result(50), "Pass")
        self.assertEqual(grades.determine_result(49.9), "Fail")

    def test_student_without_grades(self):
        summary = grades.student_summary(self.conn, self.student)
        self.assertIsNone(summary["average"])
        self.assertEqual(summary["result"], "No grades")


if __name__ == "__main__":
    unittest.main()
