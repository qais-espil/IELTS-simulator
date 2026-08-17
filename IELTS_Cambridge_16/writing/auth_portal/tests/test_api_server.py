from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from auth_portal.auth_service import authenticate_user, complete_desktop_login_request

try:
    from fastapi.testclient import TestClient
    from auth_portal.api_server import app
except ModuleNotFoundError as exc:  # pragma: no cover - dependency may be absent before install
    TestClient = None
    app = None
    MISSING_DEPENDENCY = exc.name
else:
    MISSING_DEPENDENCY = ""


@unittest.skipIf(TestClient is None, f"FastAPI test dependency is missing: {MISSING_DEPENDENCY}")
class ApiServerTests(unittest.TestCase):
    def test_signup_desktop_browser_login_and_progress_flow(self):
        with TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "auth.sqlite"
            with patch.dict("os.environ", {"IELTS_AUTH_DB_PATH": str(db_path)}):
                client = TestClient(app)

                sent: dict[str, str] = {}

                def capture_code(to_email, code, expires_at):
                    _ = expires_at
                    sent["email"] = to_email
                    sent["code"] = code

                with patch("auth_portal.auth_service.send_verification_email", side_effect=capture_code):
                    verification = client.post(
                        "/auth/request-email-verification",
                        json={"email": "apiuser@gmail.com"},
                    )
                self.assertEqual(verification.status_code, 200)
                self.assertEqual(sent["email"], "apiuser@gmail.com")

                signup = client.post(
                    "/auth/signup",
                    json={
                        "email": "apiuser@gmail.com",
                        "password": "password123",
                        "full_name": "API User",
                        "verification_code": sent["code"],
                    },
                )
                self.assertEqual(signup.status_code, 200)

                desktop_request = client.post("/desktop-login/create")
                self.assertEqual(desktop_request.status_code, 200)
                request_id = desktop_request.json()["request_id"]

                pending = client.post(
                    "/desktop-login/consume",
                    json={"request_id": request_id, "action": "api_test_launch"},
                )
                self.assertEqual(pending.status_code, 200)
                self.assertEqual(pending.json()["status"], "pending")

                user = authenticate_user("apiuser@gmail.com", "password123", db_path)
                complete_desktop_login_request(request_id, user.id, db_path)

                approved = client.post(
                    "/desktop-login/consume",
                    json={
                        "request_id": request_id,
                        "action": "api_test_launch",
                        "metadata": {"source": "test"},
                        "consume_use": False,
                    },
                )
                self.assertEqual(approved.status_code, 200)
                account = approved.json()["account"]
                self.assertEqual(account["email"], "apiuser@gmail.com")
                self.assertTrue(account["launch_granted"])
                token = account["session_token"]

                progress = client.get("/progress", headers={"Authorization": f"Bearer {token}"})
                self.assertEqual(progress.status_code, 200)
                self.assertEqual(progress.json()["progress"]["current_test"], 1)

                complete = client.post(
                    "/progress/complete-skill",
                    headers={"Authorization": f"Bearer {token}"},
                    json={"book_number": 16, "test_number": 1, "skill": "listening"},
                )
                self.assertEqual(complete.status_code, 200)
                test_one = complete.json()["progress"]["tests"][0]
                self.assertIn("listening", test_one["completed_skills"])

                second_consume = client.post(
                    "/desktop-login/consume",
                    json={"request_id": request_id, "action": "api_test_launch"},
                )
                self.assertEqual(second_consume.status_code, 401)


if __name__ == "__main__":
    unittest.main()
