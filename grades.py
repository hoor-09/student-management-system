"""Application logic: record marks, read marks, averages and results."""

import students

PASS_MARK = 50


def set_grade(conn, student_id, subject, mark, recorded_by):
    """Save a student's mark for a subject.

    Inserts the mark, or updates it if the subject already has one.
    """
    subject = subject.strip().title()
    if not subject:
        raise ValueError("Subject cannot be empty.")
    try:
        mark = float(mark)
    except (TypeError, ValueError):
        raise ValueError("Mark must be a number.")
    if not 0 <= mark <= 100:
        raise ValueError("Mark must be between 0 and 100.")
    if students.get_student(conn, student_id) is None:
        raise ValueError("Student not found.")
    conn.execute(
        """INSERT INTO grades (student_id, subject, mark, recorded_by)
           VALUES (?, ?, ?, ?)
           ON CONFLICT(student_id, subject)
           DO UPDATE SET mark = excluded.mark,
                         recorded_by = excluded.recorded_by""",
        (student_id, subject, mark, recorded_by),
    )
    conn.commit()


def get_grades(conn, student_id):
    """Return a student's marks as (subject, mark) rows."""
    return conn.execute(
        "SELECT subject, mark FROM grades "
        "WHERE student_id = ? ORDER BY subject",
        (student_id,),
    ).fetchall()


def calculate_average(marks):
    """Return the average of a list of marks, or None if the list is empty."""
    return sum(marks) / len(marks) if marks else None


def determine_result(average, pass_mark=PASS_MARK):
    """Return 'Pass' or 'Fail' for an average, or 'No grades'."""
    if average is None:
        return "No grades"
    return "Pass" if average >= pass_mark else "Fail"


def student_summary(conn, student_id):
    """Return a student's marks together with their average and result."""
    rows = get_grades(conn, student_id)
    average = calculate_average([r["mark"] for r in rows])
    return {
        "grades": rows,
        "average": average,
        "result": determine_result(average),
    }
