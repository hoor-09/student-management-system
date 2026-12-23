# Student Management System

A console-based prototype for a college. It lets students, lecturers and administrators log in and work with student records and grades. It is written in Python and stores its data in an SQLite database.

## Project documents
The planning and design documents are in the `docs/` folder: requirements, login flowchart and pseudocode, and the architecture diagram.

## Features
- Login with salted password hashing and a 3-attempt limit
- Role-based menus for students, lecturers and administrators
- Students: view their profile and grades
- Lecturers: view students, record or update grades, view a student's grades, class report
- Administrators: view students, add students, update profiles, class report
- Class report with average, Pass/Fail (pass mark 50), totals and CSV export

## Demo accounts (created automatically on first run)

| Role | Username | Password |
|---|---|---|
| Administrator | admin | Admin@123 |
| Lecturer | lecturer1 | Lecturer@123 |
| Student | layla (also aisha, omar, yusuf, mariam, khalid) | Student@123 |

## Requirements
- Python 3.9 or newer
- No extra packages are needed to run the program (SQLite is built into Python)
- Optional, for checking code style: `pip install flake8`

## How to run
    git clone https://github.com/hoor-09/student-management-system.git
    cd student-management-system
    python3 main.py

The database file `sms.db` is created automatically on the first run.

## How it handles problems
- Invalid input (empty names, bad emails, marks outside 0-100, unknown roles, non-numeric IDs) gives a clear message instead of a crash
- A failed profile update saves nothing, so a record is never half-changed
- If the report cannot be saved to a CSV file, the program says so and carries on
- A student account with no profile shows a message instead of an error
- Closing the input (Ctrl+D) or pressing Ctrl+C exits cleanly

## How to run the tests
    python3 -m unittest -v

The tests are in `test_auth.py`, `test_students.py`, `test_grades.py`, `test_reports.py` and `test_edge_cases.py`. They use a temporary in-memory database, so your real data is never touched.

## Code style
The code follows PEP 8 with lines of at most 79 characters. To check it:

    python3 -m flake8 .

## Continuous integration
Every push and pull request to `main` runs flake8 and the unit tests automatically with GitHub Actions (`.github/workflows/tests.yml`).
