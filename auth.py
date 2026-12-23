"""Application logic: password hashing, user creation and login checks."""

import hashlib
import hmac
import os
import sqlite3

ITERATIONS = 100_000
MAX_ATTEMPTS = 3
MIN_PASSWORD_LENGTH = 6
VALID_ROLES = ("student", "lecturer", "admin")


def hash_password(password, salt=None):
    """Return (hash, salt) as hex strings.

    A new random salt is used if none is given.
    """
    salt_bytes = bytes.fromhex(salt) if salt else os.urandom(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt_bytes, ITERATIONS
    )
    return digest.hex(), salt_bytes.hex()


def create_user(conn, username, password, role, full_name, commit=True):
    """Add a user with a hashed password. Return the new user id."""
    if not isinstance(username, str) or not username.strip():
        raise ValueError("Username cannot be empty.")
    if not isinstance(full_name, str) or not full_name.strip():
        raise ValueError("Full name cannot be empty.")
    if role not in VALID_ROLES:
        raise ValueError(f"Role must be one of: {', '.join(VALID_ROLES)}.")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(
            f"Password must be at least {MIN_PASSWORD_LENGTH} characters."
        )
    password_hash, salt = hash_password(password)
    try:
        cursor = conn.execute(
            "INSERT INTO users "
            "(username, password_hash, salt, role, full_name) "
            "VALUES (?, ?, ?, ?, ?)",
            (username.strip(), password_hash, salt, role, full_name.strip()),
        )
    except sqlite3.IntegrityError:
        raise ValueError("That username is already taken.")
    if commit:
        conn.commit()
    return cursor.lastrowid


def authenticate(conn, username, password):
    """Return the user record if the login is correct, otherwise None."""
    user = conn.execute(
        "SELECT * FROM users WHERE username = ?", (username,)
    ).fetchone()
    if user is None:
        return None
    candidate, _ = hash_password(password, user["salt"])
    if hmac.compare_digest(candidate, user["password_hash"]):
        return user
    return None
