# System Architecture

![Architecture diagram of the Student Management System](architecture.png)

The system has three layers. Each layer only talks to the one below it.

| Layer | File(s) | Job |
|---|---|---|
| Presentation | `main.py` | Shows the login screen and the menus for each role, and passes the user's choices down |
| Application | `auth.py`, `students.py`, `grades.py`, `reports.py` | The rules: checking passwords, managing student profiles, validating and averaging marks, building reports |
| Data | `database.py`, `sms.db` | Opens the SQLite database and keeps the `users`, `students` and `grades` tables |

**Data flow:** a user types a menu choice in `main.py`. The matching application module applies the rules and asks `database.py` to read or write the data in `sms.db`. The result travels back up to the screen. The report module can also export its results to `class_report.csv`.