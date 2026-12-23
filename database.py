"""Data layer: SQLite connection and table creation."""

import sqlite3

DB_FILE = "sms.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    salt          TEXT NOT NULL,
    role          TEXT NOT NULL
                  CHECK (role IN ('student', 'lecturer', 'admin')),
    full_name     TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS students (
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL UNIQUE REFERENCES users(user_id),
    course     TEXT NOT NULL,
    email      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS grades (
    grade_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL REFERENCES students(student_id),
    subject     TEXT NOT NULL,
    mark        REAL NOT NULL CHECK (mark >= 0 AND mark <= 100),
    recorded_by INTEGER NOT NULL REFERENCES users(user_id),
    UNIQUE (student_id, subject)
);
"""


def connect(path=DB_FILE):
    """Open the database. Rows can be read by column name."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn):
    """Create the tables if they do not exist yet."""
    conn.executescript(SCHEMA)
    conn.commit()
