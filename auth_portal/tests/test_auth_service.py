from pathlib import Path
from tempfile import TemporaryDirectory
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
    get_seat_status,
    get_user_progress,
    login,
    record_skill_completion,
    record_use,
)


class AuthServiceTests(unittest.TestCase):
    def test_signup_stops_after_twenty_seats(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            for index in range(20):
                create_user(f"student{index}@example.com", "password123", db_path=db_path)

            status = get_seat_status(db_path)
            self.assertEqual(status["capacity"], 20)
            self.assertEqual(status["used"], 20)
            self.assertEqual(status["available"], 0)
            self.assertTrue(status["is_full"])

            with self.assertRaises(AccessDenied):
                create_user("overflow@example.com", "password123", db_path=db_path)

    def test_record_use_is_analytics_and_does_not_block_active_account(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            create_user("test@example.com", "password123", "Test User", db_path)
            session = login("test@example.com", "password123", db_path)

            for _ in range(25):
                permissions = record_use(session.token, db_path=db_path)
                self.assertTrue(permissions["can_use_app"])
                self.assertFalse(permissions["upgrade_required"])

            permissions = authorize_session(session.token, db_path)
            self.assertTrue(permissions["can_use_app"])
            self.assertEqual(permissions["uses_consumed"], 25)
            self.assertIsNone(permissions["uses_remaining"])

    def test_desktop_browser_login_request_returns_desktop_session(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            create_user("browser@example.com", "password123", db_path=db_path)

            login_request = create_desktop_login_request(db_path=db_path)
            self.assertIn("request_id", login_request)

            pending = consume_desktop_login_request(login_request["request_id"], db_path=db_path)
            self.assertEqual(pending["status"], "pending")

            user = authenticate_user("browser@example.com", "password123", db_path)
            complete_desktop_login_request(login_request["request_id"], user.id, db_path)
            approved = consume_desktop_login_request(
                login_request["request_id"],
                db_path=db_path,
                consume_use=False,
            )
            self.assertEqual(approved["status"], "approved")
            account = approved["account"]
            self.assertTrue(account["launch_granted"])
            self.assertEqual(account["email"], "browser@example.com")
            self.assertEqual(account["user_id"], user.id)
            self.assertIn("session_token", account)

            with self.assertRaises(AuthError):
                consume_desktop_login_request(login_request["request_id"], db_path=db_path)

    def test_progress_requires_sequential_tests_and_blocks_retake(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            user = create_user("progress@example.com", "password123", db_path=db_path)

            progress = get_user_progress(user.id, db_path)
            self.assertEqual(progress["current_test"], 1)
            self.assertTrue(progress["tests"][0]["is_unlocked"])
            self.assertFalse(progress["tests"][1]["is_unlocked"])

            with self.assertRaises(AccessDenied):
                record_skill_completion(user.id, 16, 2, "listening", db_path=db_path)

            for skill in ("listening", "reading", "writing", "speaking"):
                progress = record_skill_completion(user.id, 16, 1, skill, db_path=db_path)

            self.assertTrue(progress["tests"][0]["is_complete"])
            self.assertTrue(progress["tests"][1]["is_unlocked"])
            self.assertEqual(progress["current_test"], 2)

            with self.assertRaises(AccessDenied):
                record_skill_completion(user.id, 16, 1, "listening", db_path=db_path)

    def test_login_rejects_bad_password(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            create_user("test@example.com", "password123", db_path=db_path)

            with self.assertRaises(AuthError):
                login("test@example.com", "wrong-password", db_path)


if __name__ == "__main__":
    unittest.main()
