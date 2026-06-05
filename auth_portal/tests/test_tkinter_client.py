import unittest
from unittest.mock import patch

from auth_portal.tkinter_client import (
    _desktop_login_url,
    launch_allowed,
    quota_label,
    require_desktop_access,
)


class TkinterClientTests(unittest.TestCase):
    def test_launch_allowed_requires_non_upgrade_account(self):
        self.assertTrue(launch_allowed({"can_use_app": True, "upgrade_required": False}))
        self.assertFalse(launch_allowed({"can_use_app": False, "upgrade_required": False}))
        self.assertFalse(launch_allowed({"can_use_app": True, "upgrade_required": True}))

    def test_quota_label_formats_seat_access(self):
        self.assertEqual(quota_label({"uses_remaining": None}), "Seat access active")
        self.assertEqual(quota_label({"uses_remaining": 3}), "3 uses remaining")

    def test_desktop_login_url_adds_request_query_param(self):
        url = _desktop_login_url("request id/123")
        self.assertEqual(
            url,
            "http://localhost:8501?desktop_login=request%20id%2F123",
        )

    def test_require_desktop_access_uses_browser_prompt_result(self):
        prompt_result = {
            "launch_granted": True,
            "email": "test@example.com",
            "user_id": 1,
            "session_token": "desktop-session",
            "uses_consumed": 0,
            "uses_remaining": None,
        }

        with patch("auth_portal.tkinter_client.prompt_for_session", return_value=prompt_result):
            account = require_desktop_access(
                app_name="Test IELTS",
                action="test_launch",
                consume_use=False,
            )

        self.assertIsNotNone(account)
        self.assertTrue(account["launch_granted"])
        self.assertEqual(account["email"], "test@example.com")
        self.assertEqual(account["user_id"], 1)


if __name__ == "__main__":
    unittest.main()
