"""Student Management System (console prototype): user interface layer."""
import getpass

import auth
import database
import grades
import reports
import seed_data
import students

REPORT_FILE = "class_report.csv"


def login_screen(conn):
    """Ask for credentials. Allow auth.MAX_ATTEMPTS tries. Return the user, or None."""
    print("\n=== STUDENT MANAGEMENT SYSTEM: LOGIN ===")
    for attempt in range(1, auth.MAX_ATTEMPTS + 1):
        username = input("Username: ").strip()
        password = getpass.getpass("Password: ")
        user = auth.authenticate(conn, username, password)
        if user:
            print(f"\nLogin successful. Welcome, {user['full_name']} ({user['role']}).")
            return user
        print(f"Invalid username or password. {auth.MAX_ATTEMPTS - attempt} attempt(s) left.")
    print("Too many failed attempts. Access denied.")
    return None


def print_students(rows):
    """Print student profiles as a table."""
    print(f"\n{'ID':<5}{'Name':<20}{'Course':<22}Email")
    print("-" * 72)
    for s in rows:
        print(f"{s['student_id']:<5}{s['full_name']:<20}{s['course']:<22}{s['email']}")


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
    """Show all students and ask for an ID. Return the chosen student, or None."""
    print_students(students.list_students(conn))
    choice = input("\nEnter student ID (or press Enter to cancel): ").strip()
    if not choice:
        return None
    if choice.isdigit():
        student = students.get_student(conn, int(choice))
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
        grades.set_grade(conn, student["student_id"], subject, mark, user["user_id"])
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
            email=input("Email: "))
        print(f"Student added with ID {student_id}.")
    except ValueError as error:
        print(f"Could not add student: {error}")


def update_profile_screen(conn):
    """Administrator screen: change a student's course and/or email."""
    student = ask_student(conn)
    if student is None:
        return
    course = input(f"New course [{student['course']}] (Enter to keep): ").strip() or None
    email = input(f"New email [{student['email']}] (Enter to keep): ").strip() or None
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
        print(f"{r['student_id']:<5}{r['name']:<20}{r['course']:<22}{average:>6}  {r['result']}")
    if totals["graded"]:
        print(f"\nStudents: {totals['students']} | Passed: {totals['passed']} | "
              f"Failed: {totals['failed']} | Pass rate: {totals['pass_rate']:.1f}%")
        print(f"Class average: {totals['class_average']:.1f}")
        print(f"Highest: {totals['highest']['name']} ({totals['highest']['average']:.1f}) | "
              f"Lowest: {totals['lowest']['name']} ({totals['lowest']['average']:.1f})")
    if input("\nExport this report to a CSV file? (y/n): ").strip().lower() == "y":
        reports.export_report_csv(rows, REPORT_FILE)
        print(f"Report saved to {REPORT_FILE}")


def student_menu(conn, user):
    student = students.get_student_by_user(conn, user["user_id"])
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


MENUS = {"student": student_menu, "lecturer": lecturer_menu, "admin": admin_menu}


def main():
    conn = database.connect()
    database.init_db(conn)
    if seed_data.seed_demo_data(conn):
        print("Demo accounts created (see README).")
    user = login_screen(conn)
    if user:
        MENUS[user["role"]](conn, user)
        print("Logged out. Goodbye.")
    conn.close()


if __name__ == "__main__":
    main()