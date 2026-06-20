import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from auth_portal.entrypoint_gate import guard_entrypoint


class EntrypointGateTests(unittest.TestCase):
    def _project_with_env(self, value: str) -> tuple[tempfile.TemporaryDirectory, Path]:
        tempdir = tempfile.TemporaryDirectory()
        root = Path(tempdir.name)
        (root / "auth_portal").mkdir()
        (root / ".env").write_text(f"IELTS_AUTH_DISABLE_GATE={value}\n", encoding="utf-8")
        entrypoint = root / "reading" / "test.py"
        entrypoint.parent.mkdir()
        entrypoint.write_text("", encoding="utf-8")
        return tempdir, entrypoint

    def test_project_env_can_disable_gate_for_direct_source_launch(self):
        tempdir, entrypoint = self._project_with_env("1")
        self.addCleanup(tempdir.cleanup)

        with patch.dict(os.environ, {}, clear=True):
            with patch("auth_portal.entrypoint_gate.require_desktop_access") as require_access:
                account = guard_entrypoint(entrypoint=entrypoint)

        require_access.assert_not_called()
        self.assertIsNotNone(account)
        self.assertTrue(account["launch_granted"])
        self.assertEqual(account["email"], "local-dev")

    def test_explicit_environment_keeps_priority_over_project_env(self):
        tempdir, entrypoint = self._project_with_env("1")
        self.addCleanup(tempdir.cleanup)
        prompt_account = {"launch_granted": True, "email": "student@example.com"}

        with patch.dict(os.environ, {"IELTS_AUTH_DISABLE_GATE": "0"}, clear=True):
            with patch(
                "auth_portal.entrypoint_gate.require_desktop_access",
                return_value=prompt_account,
            ) as require_access:
                account = guard_entrypoint(entrypoint=entrypoint)

        require_access.assert_called_once()
        self.assertEqual(account, prompt_account)

    def test_frozen_executable_ignores_project_env_bypass(self):
        tempdir, entrypoint = self._project_with_env("1")
        self.addCleanup(tempdir.cleanup)
        prompt_account = {"launch_granted": True, "email": "student@example.com"}

        with patch.dict(os.environ, {}, clear=True):
            with patch("auth_portal.entrypoint_gate.sys.frozen", True, create=True):
                with patch(
                    "auth_portal.entrypoint_gate.require_desktop_access",
                    return_value=prompt_account,
                ) as require_access:
                    account = guard_entrypoint(entrypoint=entrypoint)

        require_access.assert_called_once()
        self.assertEqual(account, prompt_account)


if __name__ == "__main__":
    unittest.main()
