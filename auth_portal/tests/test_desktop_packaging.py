from pathlib import Path
from types import SimpleNamespace
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import ielts_cambridge_16_app as desktop_app
from auth_portal import build_desktop_exe


class DesktopPackagingTests(unittest.TestCase):
    def test_old_speaking_files_do_not_mark_a_reset_attempt_report_ready(self):
        app = desktop_app.Cambridge16DesktopApp.__new__(desktop_app.Cambridge16DesktopApp)
        app._report_files = Mock(return_value=[Path("old-report.docx")])

        states = app._report_states(
            {"test_number": 1, "completed_skills": []}
        )

        self.assertEqual(states["speaking"], "awaiting")

    def test_speaking_paths_and_build_inputs_use_the_word_report_pipeline(self):
        for test_number, test in desktop_app.TESTS.items():
            self.assertEqual(test["speaking"].parent, desktop_app.SPEAKING_DIR)
            self.assertEqual(test["speaking"].name, f"16 cam speaking test {test_number}.py")

        args = SimpleNamespace(
            name="IELTSTest",
            dist_dir=str(Path(tempfile.gettempdir()) / "ielts-dist"),
            console=False,
        )
        command = build_desktop_exe.pyinstaller_command(args, Path("desktop.env"))
        self.assertIn(str(build_desktop_exe.SPEAKING_DIR), command)
        self.assertIn("speaking_app", command)
        self.assertIn("speaking_word_report", command)
        self.assertIn("openpyxl", command)
        self.assertIn(
            build_desktop_exe.add_data_value(build_desktop_exe.SPEAKING_DIR / "audio", "audio"),
            command,
        )
        for wrapper in build_desktop_exe.SPEAKING_WRAPPERS:
            self.assertIn(build_desktop_exe.add_data_value(wrapper, "speaking"), command)

    def test_writing_path_resolves_to_existing_simulator(self):
        self.assertTrue(desktop_app.WRITING_APP_PATH.is_file())
        for test in desktop_app.TESTS.values():
            self.assertEqual(test["writing"], desktop_app.WRITING_APP_PATH)

    def test_writing_stays_open_at_time_up_and_closes_after_valid_submit(self):
        events = []
        instance = None

        class FakeRoot:
            def __init__(self):
                self.destroyed = False

            def after(self, _delay, callback):
                callback()

            def destroy(self):
                self.destroyed = True
                events.append("destroy")

            def protocol(self, *_args):
                return None

        class FakeWritingSimulator:
            def __init__(self, **_kwargs):
                nonlocal instance
                self.root = FakeRoot()
                instance = self

            def submit_answer(self):
                events.append("submit")
                return True

            def time_up(self):
                events.append("time_up")

            def stop_timer_callback(self):
                events.append("stop_timer")

        module = SimpleNamespace(IELTSWritingSimulator=FakeWritingSimulator)

        def fake_wait(root):
            instance.time_up()
            self.assertFalse(root.destroyed)
            self.assertTrue(instance.submit_answer())

        with patch("ielts_cambridge_16_app.load_module", return_value=module):
            with patch("ielts_cambridge_16_app.wait_for_window", side_effect=fake_wait):
                result = desktop_app.run_writing(1)

        self.assertEqual(result, {})
        self.assertEqual(events, ["time_up", "submit", "stop_timer", "destroy"])

    def test_writing_rejected_submit_does_not_close_or_complete(self):
        instance = None

        class FakeRoot:
            def __init__(self):
                self.destroyed = False

            def after(self, _delay, callback):
                callback()

            def destroy(self):
                self.destroyed = True

            def protocol(self, *_args):
                return None

        class FakeWritingSimulator:
            def __init__(self, **_kwargs):
                nonlocal instance
                self.root = FakeRoot()
                self.timer_stopped = False
                instance = self

            def submit_answer(self):
                return False

            def time_up(self):
                return None

            def stop_timer_callback(self):
                self.timer_stopped = True

        module = SimpleNamespace(IELTSWritingSimulator=FakeWritingSimulator)

        def fake_wait(root):
            self.assertFalse(instance.submit_answer())
            self.assertFalse(root.destroyed)

        with patch("ielts_cambridge_16_app.load_module", return_value=module):
            with patch("ielts_cambridge_16_app.wait_for_window", side_effect=fake_wait):
                result = desktop_app.run_writing(1)

        self.assertIsNone(result)
        self.assertFalse(instance.timer_stopped)

    def test_main_without_embedded_session_shows_download_message(self):
        with patch("ielts_cambridge_16_app.speaking_child_exit_code", return_value=None):
            with patch("ielts_cambridge_16_app.embedded_session_account", return_value=None):
                with patch("ielts_cambridge_16_app.local_development_account", return_value=None):
                    with patch("ielts_cambridge_16_app.show_download_again_message") as show_message:
                        with patch("ielts_cambridge_16_app.Cambridge16DesktopApp") as app_class:
                            self.assertEqual(desktop_app.main(), 0)

        show_message.assert_called_once()
        app_class.assert_not_called()

    def test_main_uses_local_development_account(self):
        account = {"user_id": 1, "email": "local.development@gmail.com"}
        app = Mock()
        with patch("ielts_cambridge_16_app.speaking_child_exit_code", return_value=None):
            with patch("ielts_cambridge_16_app.embedded_session_account", return_value=None):
                with patch(
                    "ielts_cambridge_16_app.local_development_account",
                    return_value=account,
                ):
                    with patch(
                        "ielts_cambridge_16_app.Cambridge16DesktopApp",
                        return_value=app,
                    ) as app_class:
                        self.assertEqual(desktop_app.main(), 0)

        app_class.assert_called_once_with(account)
        app.mainloop.assert_called_once_with()

    def test_local_development_account_is_disabled_for_frozen_app(self):
        with patch.dict(
            desktop_app.os.environ,
            {"IELTS_AUTH_DISABLE_GATE": "1"},
            clear=True,
        ):
            with patch.object(desktop_app.sys, "frozen", True, create=True):
                with patch("ielts_cambridge_16_app.get_user_by_email") as get_user:
                    self.assertIsNone(desktop_app.local_development_account())

        get_user.assert_not_called()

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

        def fake_popen(command, cwd, env):
            captured["command"] = command
            captured["cwd"] = cwd
            captured["env"] = env
            Path(command[-1]).write_text("completed", encoding="utf-8")
            return SimpleNamespace(returncode=0)

        with tempfile.TemporaryDirectory() as tmpdir:
            expected_executable = str(Path(tmpdir) / "IELTSCambridge16Desktop.exe")
            with patch.object(desktop_app.sys, "frozen", True, create=True):
                with patch.object(desktop_app.sys, "executable", expected_executable):
                    with patch("ielts_cambridge_16_app.subprocess.Popen", side_effect=fake_popen):
                        expected_answers_dir = desktop_app.get_answers_dir()
                        expected_working_dir = desktop_app.get_working_dir()
                        self.assertEqual(
                            desktop_app.run_speaking(1),
                            {"report_status": "processing"},
                        )

        command = captured["command"]
        self.assertEqual(command[0], expected_executable)
        self.assertEqual(command[1], desktop_app.SPEAKING_CHILD_ARG)
        self.assertEqual(command[2], "1")
        self.assertIn("IELTS_AUTH_DISABLE_GATE", captured["env"])
        self.assertEqual(Path(captured["env"]["IELTS_ANSWERS_DIR"]), expected_answers_dir / "test1")
        self.assertEqual(Path(captured["cwd"]), expected_working_dir)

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
