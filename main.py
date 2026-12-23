"""Student Management System (console prototype): user interface layer."""

import getpass
import sqlite3
import sys

import auth
import database
import grades
import reports
import seed_data
import students

REPORT_FILE = "class_report.csv"


def login_screen(conn):
    """Ask for credentials, allowing auth.MAX_ATTEMPTS tries.

    Return the user, or None if every attempt failed.
    """
    print("\n=== STUDENT MANAGEMENT SYSTEM: LOGIN ===")
    for attempt in range(1, auth.MAX_ATTEMPTS + 1):
        username = input("Username: ").strip()
        password = getpass.getpass("Password: ")
        user = auth.authenticate(conn, username, password)
        if user:
            print(
                f"\nLogin successful. "
                f"Welcome, {user['full_name']} ({user['role']})."
            )
            return user
        print(
            "Invalid username or password. "
            f"{auth.MAX_ATTEMPTS - attempt} attempt(s) left."
        )
    print("Too many failed attempts. Access denied.")
    return None


def print_students(rows):
    """Print student profiles as a table."""
    print(f"\n{'ID':<5}{'Name':<20}{'Course':<22}Email")
    print("-" * 72)
    for s in rows:
        print(
            f"{s['student_id']:<5}{s['full_name']:<20}"
            f"{s['course']:<22}{s['email']}"
        )


def print_grades(conn, student_id, name):
    """Print one student's marks, average and result."""
    summary = grades.student_summary(conn, student_id)
    print(f"\nGrades for {name}")
    print(f"{'Subject':<16}{'Mark':>6}")
    print("-" * 22)
    for g in summary["grades"]:
        print(f"{g['subject']:<16}{g['mark']:>6.1f}")
    if summary["average"] is None:
        print("No grades recorded yet.")
    else:
        print("-" * 22)
        print(f"{'Average':<16}{summary['average']:>6.1f}")
        print(f"Result: {summary['result']}")


def ask_student(conn):
    """Show all students and ask for an ID.

    Return the chosen student, or None.
    """
    print_students(students.list_students(conn))
    choice = input("\nEnter student ID (or press Enter to cancel): ").strip()
    if not choice:
        return None
    try:
        student = students.get_student(conn, int(choice))
    except ValueError:  # not a whole number, for example "abc" or "1.5"
        student = None
    if student:
        return student
    print("Student not found.")
    return None


def record_grade(conn, user):
    """Lecturer screen: record or update a mark."""
    student = ask_student(conn)
    if student is None:
        return
    subject = input("Subject: ")
    mark = input("Mark (0-100): ")
    try:
        grades.set_grade(
            conn, student["student_id"], subject, mark, user["user_id"]
        )
        print("Grade saved.")
    except ValueError as error:
        print(f"Could not save grade: {error}")


def add_student_screen(conn):
    """Administrator screen: create a student account and profile."""
    print("\nAdd a new student")
    try:
        student_id = students.add_student(
            conn,
            username=input("Username: ").strip(),
            password=getpass.getpass("Temporary password: "),
            full_name=input("Full name: ").strip(),
            course=input("Course: "),
            email=input("Email: "),
        )
        print(f"Student added with ID {student_id}.")
    except ValueError as error:
        print(f"Could not add student: {error}")


def update_profile_screen(conn):
    """Administrator screen: change a student's course and/or email."""
    student = ask_student(conn)
    if student is None:
        return
    course = (
        input(f"New course [{student['course']}] (Enter to keep): ").strip()
        or None
    )
    email = (
        input(f"New email [{student['email']}] (Enter to keep): ").strip()
        or None
    )
    try:
        students.update_profile(conn, student["student_id"], course, email)
        print("Profile updated.")
    except ValueError as error:
        print(f"Could not update profile: {error}")


def show_class_report(conn):
    """Print the class report and offer to export it to a CSV file."""
    rows = reports.class_report(conn)
    totals = reports.report_totals(rows)
    print("\n===== CLASS REPORT =====")
    print(f"{'ID':<5}{'Name':<20}{'Course':<22}{'Avg':>6}  Result")
    print("-" * 62)
    for r in rows:
        average = "-" if r["average"] is None else f"{r['average']:.1f}"
        print(
            f"{r['student_id']:<5}{r['name']:<20}{r['course']:<22}"
            f"{average:>6}  {r['result']}"
        )
    if totals["graded"]:
        print(
            f"\nStudents: {totals['students']} | Passed: {totals['passed']} | "
            f"Failed: {totals['failed']} | "
            f"Pass rate: {totals['pass_rate']:.1f}%"
        )
        print(f"Class average: {totals['class_average']:.1f}")
        highest, lowest = totals["highest"], totals["lowest"]
        print(
            f"Highest: {highest['name']} ({highest['average']:.1f}) | "
            f"Lowest: {lowest['name']} ({lowest['average']:.1f})"
        )
    if (
        input("\nExport this report to a CSV file? (y/n): ").strip().lower()
        == "y"
    ):
        try:
            reports.export_report_csv(rows, REPORT_FILE)
            print(f"Report saved to {REPORT_FILE}")
        except OSError as error:
            print(f"Could not save the report: {error.strerror}.")


def student_menu(conn, user):
    """Menu for a student: view their own profile and grades."""
    student = students.get_student_by_user(conn, user["user_id"])
    if student is None:
        print("No student profile is linked to this account.")
        print("Please contact an administrator.")
        return
    while True:
        print("\n--- STUDENT MENU ---")
        print("1. View my profile")
        print("2. View my grades")
        print("3. Logout")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            print_students([student])
        elif choice == "2":
            print_grades(conn, student["student_id"], user["full_name"])
        elif choice == "3":
            break
        else:
            print("Please choose 1, 2 or 3.")


def lecturer_menu(conn, user):
    """Menu for a lecturer: students, grades and the class report."""
    while True:
        print("\n--- LECTURER MENU ---")
        print("1. View all students")
        print("2. Record or update a grade")
        print("3. View a student's grades")
        print("4. Generate class report")
        print("5. Logout")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            print_students(students.list_students(conn))
        elif choice == "2":
            record_grade(conn, user)
        elif choice == "3":
            student = ask_student(conn)
            if student:
                print_grades(conn, student["student_id"], student["full_name"])
        elif choice == "4":
            show_class_report(conn)
        elif choice == "5":
            break
        else:
            print("Please choose 1, 2, 3, 4 or 5.")


def admin_menu(conn, user):
    """Menu for an administrator: add and update students, class report."""
    while True:
        print("\n--- ADMINISTRATOR MENU ---")
        print("1. View all students")
        print("2. Add a new student")
        print("3. Update a student's profile")
        print("4. Generate class report")
        print("5. Logout")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            print_students(students.list_students(conn))
        elif choice == "2":
            add_student_screen(conn)
        elif choice == "3":
            update_profile_screen(conn)
        elif choice == "4":
            show_class_report(conn)
        elif choice == "5":
            break
        else:
            print("Please choose 1, 2, 3, 4 or 5.")


MENUS = {
    "student": student_menu,
    "lecturer": lecturer_menu,
    "admin": admin_menu,
}


def main(db_path=database.DB_FILE):
    """Run the application. Return 0 on a normal exit and 1 on an error."""
    try:
        conn = database.connect(db_path)
    except sqlite3.Error as error:
        print(f"Error: could not open the database: {error}.")
        return 1
    try:
        database.init_db(conn)
        if seed_data.seed_demo_data(conn):
            print("Demo accounts created (see README).")
        user = login_screen(conn)
        if user:
            MENUS[user["role"]](conn, user)
            print("Logged out. Goodbye.")
    except (EOFError, KeyboardInterrupt):
        print("\nInput ended. Goodbye.")
    except sqlite3.Error as error:
        print(f"Database error: {error}.")
        return 1
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
