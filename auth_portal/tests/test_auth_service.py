from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3
import unittest

from auth_portal.auth_service import (
    AccessDenied,
    AuthError,
    authenticate_user,
    authorize_session,
    complete_desktop_login_request,
    consume_desktop_login_request,
    create_desktop_login_request,
    create_user,
    login,
    record_use,
    set_user_plan,
)


class AuthServiceTests(unittest.TestCase):
    def test_free_user_is_blocked_after_twenty_uses(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            create_user("test@example.com", "password123", "Test User", db_path)

            session = login("test@example.com", "password123", db_path)
            permissions = authorize_session(session.token, db_path)
            self.assertTrue(permissions["can_use_app"])
            self.assertEqual(permissions["uses_remaining"], 20)

            for _ in range(20):
                record_use(session.token, db_path=db_path)

            permissions = authorize_session(session.token, db_path)
            self.assertFalse(permissions["can_use_app"])
            self.assertTrue(permissions["upgrade_required"])
            self.assertEqual(permissions["uses_consumed"], 20)
            self.assertEqual(permissions["uses_remaining"], 0)

            with self.assertRaises(AccessDenied):
                record_use(session.token, db_path=db_path)

    def test_record_use_allows_twentieth_launch_then_blocks_twenty_first(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            user = create_user("edge@example.com", "password123", db_path=db_path)
            session = login("edge@example.com", "password123", db_path)

            conn = sqlite3.connect(db_path)
            try:
                conn.execute("UPDATE users SET use_count = 19 WHERE id = ?", (user.id,))
                conn.commit()
            finally:
                conn.close()

            permissions = record_use(session.token, db_path=db_path)
            self.assertEqual(permissions["uses_consumed"], 20)
            self.assertEqual(permissions["uses_remaining"], 0)

            with self.assertRaises(AccessDenied):
                record_use(session.token, db_path=db_path)

    def test_paid_plan_has_unlimited_access(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            create_user("paid@example.com", "password123", db_path=db_path)
            set_user_plan("paid@example.com", "paid", db_path)
            session = login("paid@example.com", "password123", db_path)

            permissions = authorize_session(session.token, db_path)
            self.assertTrue(permissions["can_use_app"])
            self.assertIsNone(permissions["uses_remaining"])

            updated = record_use(session.token, db_path=db_path)
            self.assertIsNone(updated["uses_remaining"])
            self.assertEqual(updated["uses_consumed"], 0)

    def test_desktop_browser_login_request_can_be_consumed_once(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            create_user("browser@example.com", "password123", db_path=db_path)

            login_request = create_desktop_login_request(db_path=db_path)
            self.assertIn("request_id", login_request)

            pending = consume_desktop_login_request(login_request["request_id"], db_path=db_path)
            self.assertEqual(pending["status"], "pending")

            user = authenticate_user("browser@example.com", "password123", db_path)
            complete_desktop_login_request(login_request["request_id"], user.id, db_path)
            approved = consume_desktop_login_request(login_request["request_id"], db_path=db_path)
            self.assertEqual(approved["status"], "approved")
            self.assertTrue(approved["account"]["launch_granted"])
            self.assertEqual(approved["account"]["email"], "browser@example.com")
            self.assertEqual(approved["account"]["uses_consumed"], 1)
            self.assertEqual(approved["account"]["uses_remaining"], 19)

            with self.assertRaises(AuthError):
                consume_desktop_login_request(login_request["request_id"], db_path=db_path)

    def test_login_rejects_bad_password(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            create_user("test@example.com", "password123", db_path=db_path)

            with self.assertRaises(AuthError):
                login("test@example.com", "wrong-password", db_path)


if __name__ == "__main__":
    unittest.main()
