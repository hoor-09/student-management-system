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

## How to run
    python3 main.py

## How to run the tests
    python3 -m unittest -v