"""Unit tests for authentication. Run all tests with: python3 -m unittest -v"""

import time
import unittest

import auth
import database


def new_db():
    conn = database.connect(":memory:")
    database.init_db(conn)
    return conn


class TestAuth(unittest.TestCase):
    def setUp(self):
        self.conn = new_db()
        auth.create_user(self.conn, "sara", "Secret@1", "student", "Sara Test")

    def test_password_is_stored_hashed(self):
        stored = self.conn.execute(
            "SELECT password_hash FROM users WHERE username = 'sara'"
        ).fetchone()[0]
        self.assertNotEqual(stored, "Secret@1")
        self.assertEqual(len(stored), 64)  # SHA-256 digest in hex

    def test_same_password_gives_different_hashes(self):
        auth.create_user(self.conn, "sam", "Secret@1", "student", "Sam Test")
        hashes = [
            row[0]
            for row in self.conn.execute("SELECT password_hash FROM users")
        ]
        self.assertEqual(len(set(hashes)), 2)  # different random salts

    def test_correct_login(self):
        user = auth.authenticate(self.conn, "sara", "Secret@1")
        self.assertIsNotNone(user)
        self.assertEqual(user["role"], "student")

    def test_wrong_password_is_rejected(self):
        self.assertIsNone(
            auth.authenticate(self.conn, "sara", "wrong-password")
        )

    def test_unknown_user_is_rejected(self):
        self.assertIsNone(auth.authenticate(self.conn, "nobody", "Secret@1"))

    def test_duplicate_username_is_rejected(self):
        with self.assertRaises(ValueError):
            auth.create_user(
                self.conn, "sara", "Another@1", "student", "Other Sara"
            )

    def test_short_password_is_rejected(self):
        with self.assertRaises(ValueError):
            auth.create_user(self.conn, "tim", "abc", "student", "Tim Test")

    def test_login_responds_within_two_seconds(self):
        start = time.time()
        auth.authenticate(self.conn, "sara", "Secret@1")
        self.assertLess(time.time() - start, 2)


if __name__ == "__main__":
    unittest.main()
