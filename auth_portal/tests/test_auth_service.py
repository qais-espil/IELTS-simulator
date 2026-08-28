from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime, timezone
import unittest
from unittest.mock import patch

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
    request_email_verification,
    send_verification_email,
)


def create_test_user(email: str, password: str = "password123", full_name: str = "", db_path=None):
    return create_user(
        email,
        password,
        full_name,
        db_path,
        require_email_verification=False,
    )


def request_code(email: str, db_path):
    sent: dict[str, str] = {}

    def capture_code(to_email, code, expires_at):
        _ = expires_at
        sent["email"] = to_email
        sent["code"] = code

    with patch("auth_portal.auth_service.send_verification_email", side_effect=capture_code):
        request_email_verification(email, db_path=db_path)
    return sent


class AuthServiceTests(unittest.TestCase):
    def test_verification_email_supports_smtp_ssl(self):
        smtp_settings = {
            "IELTS_SMTP_HOST": "smtp.gmail.com",
            "IELTS_SMTP_PORT": "465",
            "IELTS_SMTP_USERNAME": "sender@gmail.com",
            "IELTS_SMTP_PASSWORD": "app-password",
            "IELTS_SMTP_FROM_EMAIL": "sender@gmail.com",
            "IELTS_SMTP_STARTTLS": "0",
            "IELTS_SMTP_USE_SSL": "1",
        }
        with patch.dict("os.environ", smtp_settings, clear=False), patch(
            "auth_portal.auth_service.smtplib.SMTP_SSL"
        ) as smtp_ssl:
            connection = smtp_ssl.return_value.__enter__.return_value
            send_verification_email(
                "student@gmail.com",
                "123456",
                datetime.now(timezone.utc),
            )

        smtp_ssl.assert_called_once_with("smtp.gmail.com", 465, timeout=20)
        connection.starttls.assert_not_called()
        connection.login.assert_called_once_with("sender@gmail.com", "app-password")
        connection.send_message.assert_called_once()

    def test_signup_stops_after_twenty_seats(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            for index in range(20):
                create_test_user(f"student{index}@gmail.com", db_path=db_path)

            status = get_seat_status(db_path)
            self.assertEqual(status["capacity"], 20)
            self.assertEqual(status["used"], 20)
            self.assertEqual(status["available"], 0)
            self.assertTrue(status["is_full"])

            with self.assertRaises(AccessDenied):
                create_test_user("overflow@gmail.com", db_path=db_path)

    def test_record_use_is_analytics_and_does_not_block_active_account(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            create_test_user("tester@gmail.com", "password123", "Test User", db_path)
            session = login("tester@gmail.com", "password123", db_path)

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
            create_test_user("browser@gmail.com", db_path=db_path)

            login_request = create_desktop_login_request(db_path=db_path)
            self.assertIn("request_id", login_request)

            pending = consume_desktop_login_request(login_request["request_id"], db_path=db_path)
            self.assertEqual(pending["status"], "pending")

            user = authenticate_user("browser@gmail.com", "password123", db_path)
            complete_desktop_login_request(login_request["request_id"], user.id, db_path)
            approved = consume_desktop_login_request(
                login_request["request_id"],
                db_path=db_path,
                consume_use=False,
            )
            self.assertEqual(approved["status"], "approved")
            account = approved["account"]
            self.assertTrue(account["launch_granted"])
            self.assertEqual(account["email"], "browser@gmail.com")
            self.assertEqual(account["user_id"], user.id)
            self.assertIn("session_token", account)

            with self.assertRaises(AuthError):
                consume_desktop_login_request(login_request["request_id"], db_path=db_path)

    def test_progress_requires_sequential_tests_and_blocks_retake(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            user = create_test_user("progress@gmail.com", db_path=db_path)

            progress = get_user_progress(user.id, db_path)
            self.assertEqual(progress["current_test"], 1)
            self.assertEqual(
                progress["skills"],
                ["speaking", "listening", "reading", "writing"],
            )
            self.assertEqual(
                progress["tests"][0]["remaining_skills"],
                ["speaking", "listening", "reading", "writing"],
            )
            self.assertTrue(progress["tests"][0]["is_unlocked"])
            self.assertFalse(progress["tests"][1]["is_unlocked"])

            with self.assertRaises(AccessDenied):
                record_skill_completion(user.id, 16, 2, "listening", db_path=db_path)

            with self.assertRaises(AccessDenied):
                record_skill_completion(user.id, 16, 1, "listening", db_path=db_path)

            for skill in ("speaking", "listening", "reading", "writing"):
                progress = record_skill_completion(user.id, 16, 1, skill, db_path=db_path)

            self.assertTrue(progress["tests"][0]["is_complete"])
            self.assertTrue(progress["tests"][1]["is_unlocked"])
            self.assertEqual(progress["current_test"], 2)

            with self.assertRaises(AccessDenied):
                record_skill_completion(user.id, 16, 1, "speaking", db_path=db_path)

    def test_progress_includes_persisted_skill_results(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            user = create_test_user("results@gmail.com", db_path=db_path)

            record_skill_completion(user.id, 16, 1, "speaking", db_path=db_path)
            progress = record_skill_completion(
                user.id,
                16,
                1,
                "listening",
                metadata={"result": {"score": 34, "total": 40, "band": "7.5"}},
                db_path=db_path,
            )

            listening = progress["tests"][0]["skill_results"]["listening"]
            self.assertEqual(listening["result"]["score"], 34)
            self.assertEqual(listening["result"]["total"], 40)
            self.assertEqual(listening["result"]["band"], "7.5")
            self.assertTrue(listening["completed_at"])

    def test_signup_rejects_unapproved_email_domains(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            with self.assertRaises(AuthError):
                create_test_user("student@example.com", db_path=db_path)
            with self.assertRaises(AuthError):
                request_email_verification("student@example.com", db_path=db_path)

    def test_allowed_email_normalization_trims_and_lowercases(self):
        from auth_portal.auth_service import validate_allowed_signup_email

        self.assertEqual(
            validate_allowed_signup_email("  Student123@GMAIL.com "),
            "student123@gmail.com",
        )
        self.assertEqual(
            validate_allowed_signup_email("Student_Name-1@Outlook.Com"),
            "student_name-1@outlook.com",
        )

    def test_strict_signup_email_rules_accept_provider_formats(self):
        from auth_portal.auth_service import validate_allowed_signup_email

        valid_addresses = (
            "abc123@gmail.com",
            "name.test123@gmail.com",
            "a@hotmail.com",
            "name_test-1@hotmail.com",
            "name.test_1@outlook.com",
        )

        for email in valid_addresses:
            with self.subTest(email=email):
                self.assertEqual(validate_allowed_signup_email(email), email)

    def test_strict_signup_email_rules_reject_invalid_formats(self):
        from auth_portal.auth_service import validate_allowed_signup_email

        invalid_addresses = (
            "",
            "student@example.com",
            "abcde@gmail.com",
            "abcdefghijklmnopqrstuvwxyzabcde@gmail.com",
            ".student@gmail.com",
            "student.@gmail.com",
            "student..test@gmail.com",
            "student_test@gmail.com",
            "student-test@gmail.com",
            "student+test@gmail.com",
            "abuse@gmail.com",
            "postmaster@gmail.com",
            ".student@hotmail.com",
            "student.@outlook.com",
            "student..test@hotmail.com",
            "student+test@outlook.com",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa@outlook.com",
            "student@mail.gmail.com",
            "student@gmail.com.",
            "student@gmail.com,",
            "student @gmail.com",
            "student@gmail.com\nbcc@example.com",
            "mailto:student@gmail.com",
            "Student＠outlook.com",
            "student@gmail.com\u200b",
        )

        for email in invalid_addresses:
            with self.subTest(email=email):
                with self.assertRaises(AuthError):
                    validate_allowed_signup_email(email)

    def test_signup_requires_email_verification_code(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            sent = request_code("verified@gmail.com", db_path)

            with self.assertRaises(AuthError):
                create_user("verified@gmail.com", "password123", db_path=db_path)
            wrong_code = "000000" if sent["code"] != "000000" else "111111"
            with self.assertRaises(AuthError):
                create_user(
                    "verified@gmail.com",
                    "password123",
                    db_path=db_path,
                    verification_code=wrong_code,
                )

            user = create_user(
                "verified@gmail.com",
                "password123",
                "Verified User",
                db_path,
                verification_code=sent["code"],
            )
            self.assertEqual(user.email, "verified@gmail.com")
            self.assertEqual(sent["email"], "verified@gmail.com")

    def test_login_rejects_bad_password(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            create_test_user("tester@gmail.com", db_path=db_path)

            with self.assertRaises(AuthError):
                login("tester@gmail.com", "wrong-password", db_path)


if __name__ == "__main__":
    unittest.main()
