# Client Brief and Requirements

## 1. Client brief
A college needs a system to manage student records and make academic information easier to access. The users are students, lecturers and administrators. The system must provide login and authentication, student profile management, grade recording and viewing, and report generation. The constraints are limited development time, secure handling of student data, and a simple, easy-to-use interface.

## 2. Brief analysis

| Question | Answer |
|---|---|
| Project background | The college wants one system for student records and results, so the information is easy to find and keep up to date |
| Target users | Students (see their own profile and grades), lecturers (record grades and see students), administrators (manage student accounts and produce reports) |
| Business requirement | Manage student records securely and give each user quick access to the academic information they need |
| Expected features | Login, profile management, grade recording and viewing, report generation |
| Constraints | Limited time, so the first version is a console prototype with a small SQLite database and the most important features first. Student data must be handled securely, so passwords are hashed and each role sees only its own options. The interface must be simple, so it is menu-driven |

## 3. Stakeholders
Students, lecturers, administrators, the college (the client) and the developer.

## 4. Requirements

| ID | Requirement | Type | Priority |
|---|---|---|---|
| FR01 | Users can log in with a username and password | Functional | High |
| FR02 | Students can view their own profile and grades | Functional | High |
| FR03 | Lecturers can record and update student marks (0 to 100) | Functional | High |
| FR04 | Lecturers and administrators can view the list of students | Functional | Medium |
| FR05 | Administrators can add new students and update their profiles | Functional | Medium |
| FR06 | Lecturers and administrators can generate a class report (average and Pass/Fail, with a pass mark of 50) and export it to a CSV file | Functional | Medium |
| FR07 | Each role sees only the options for its role | Functional | High |
| NFR01 | Passwords are stored as salted hashes, never as plain text | Non-functional (security) | High |
| NFR02 | Login and other actions respond within 2 seconds | Non-functional (performance) | Medium |
| NFR03 | The interface is a simple menu with clear messages | Non-functional (usability) | Medium |
| NFR04 | Invalid input (marks outside 0 to 100, a bad email, a duplicate username) is rejected with a clear message and nothing is saved | Non-functional (reliability) | High |
| NFR05 | The code is organised in separate layers (interface, logic, data) | Non-functional (maintainability) | Medium |

## 5. User stories and acceptance criteria

**Story 1:** As a student, I want to log in securely so that only I can see my grades.
- Correct details open the student menu.
- Wrong details show an error message.
- After 3 failed attempts access is denied.

**Story 2:** As a student, I want to view my grades so that I can follow my progress.
- The screen shows each subject, its mark, the average and the result.

**Story 3:** As a lecturer, I want to record grades so that results are stored.
- Marks from 0 to 100 are accepted and other values are rejected.
- Entering a mark again for the same subject updates it instead of adding a duplicate.

**Story 4:** As an administrator, I want to add and update students so that records stay current.
- A valid email address is required.
- A username that already exists is rejected.

**Story 5:** As a lecturer or administrator, I want a class report so that I can see who passed and failed.
- The report lists every student with their average and result, plus the totals.
- The report can be exported to a CSV file.