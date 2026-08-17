from pathlib import Path
from types import SimpleNamespace
import os
import tempfile
import unittest
from unittest.mock import patch

import ielts_cambridge_16_app as desktop_app


class DesktopPackagingTests(unittest.TestCase):
    def test_main_without_embedded_session_shows_download_message(self):
        with patch("ielts_cambridge_16_app.speaking_child_exit_code", return_value=None):
            with patch("ielts_cambridge_16_app.embedded_session_account", return_value=None):
                with patch("ielts_cambridge_16_app.show_download_again_message") as show_message:
                    with patch("ielts_cambridge_16_app.Cambridge16DesktopApp") as app_class:
                        self.assertEqual(desktop_app.main(), 0)

        show_message.assert_called_once()
        app_class.assert_not_called()

    def test_embedded_session_account_uses_token_without_browser_prompt(self):
        payload = {
            "session_token": "desktop-token",
            "email": "student@example.com",
        }
        account_payload = {
            "user_id": 1,
            "email": "student@example.com",
            "can_use_app": True,
            "upgrade_required": False,
        }

        with patch.dict(desktop_app.EMBEDDED_DESKTOP_CONFIG, payload, clear=True):
            with patch("ielts_cambridge_16_app.get_api_url", return_value=""):
                with patch("ielts_cambridge_16_app.record_use") as record_use:
                    with patch(
                        "ielts_cambridge_16_app.authorize_session",
                        return_value=account_payload,
                    ) as authorize_session:
                        account = desktop_app.embedded_session_account()

        record_use.assert_called_once()
        authorize_session.assert_called_once_with("desktop-token")
        self.assertIsNotNone(account)
        self.assertEqual(account["email"], "student@example.com")
        self.assertEqual(account["session_token"], "desktop-token")
        self.assertTrue(account["launch_granted"])

    def test_frozen_speaking_runner_relaunches_exe_child_mode(self):
        captured = {}

        def fake_run(command, cwd, env, check):
            captured["command"] = command
            captured["cwd"] = cwd
            captured["env"] = env
            captured["check"] = check
            Path(command[-1]).write_text("completed", encoding="utf-8")
            return SimpleNamespace(returncode=0)

        with patch.object(desktop_app.sys, "frozen", True, create=True):
            with patch("ielts_cambridge_16_app.subprocess.run", side_effect=fake_run):
                expected_answers_dir = desktop_app.get_answers_dir()
                expected_working_dir = desktop_app.get_working_dir()
                self.assertTrue(desktop_app.run_speaking(1))

        command = captured["command"]
        self.assertEqual(command[0], desktop_app.sys.executable)
        self.assertEqual(command[1], desktop_app.SPEAKING_CHILD_ARG)
        self.assertEqual(command[2], "1")
        self.assertIn("IELTS_AUTH_DISABLE_GATE", captured["env"])
        self.assertEqual(Path(captured["env"]["IELTS_ANSWERS_DIR"]), expected_answers_dir / "test1")
        self.assertEqual(Path(captured["cwd"]), expected_working_dir)
        self.assertFalse(captured["check"])

    def test_speaking_child_uses_executable_answers_dir(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            exe_path = Path(tmpdir) / "IELTSCambridge16Desktop.exe"
            exe_path.write_text("", encoding="utf-8")
            marker_path = Path(tmpdir) / "completed.marker"

            def fake_load_module(path, prefix):
                Path(os.environ["IELTS_SKILL_COMPLETION_MARKER"]).write_text("completed", encoding="utf-8")
                return SimpleNamespace()

            with patch.dict(os.environ, {}, clear=True):
                with patch.object(desktop_app.sys, "frozen", True, create=True):
                    with patch.object(desktop_app.sys, "executable", str(exe_path)):
                        with patch("ielts_cambridge_16_app.load_module", side_effect=fake_load_module):
                            self.assertTrue(desktop_app.run_speaking_child(1, marker_path))

                        expected_answers = exe_path.parent / "answers" / "test1"
                        self.assertEqual(Path(os.environ["IELTS_ANSWERS_DIR"]), expected_answers)
                        self.assertTrue(expected_answers.is_dir())

    def test_speaking_child_exit_code_ignores_normal_launch(self):
        self.assertIsNone(desktop_app.speaking_child_exit_code(["app.exe"]))

    def test_speaking_child_exit_code_rejects_bad_args(self):
        with patch("builtins.print"):
            self.assertEqual(
                desktop_app.speaking_child_exit_code(["app.exe", desktop_app.SPEAKING_CHILD_ARG]),
                2,
            )


if __name__ == "__main__":
    unittest.main()
