from pathlib import Path
from tempfile import TemporaryDirectory
import os
import unittest
from unittest.mock import patch

import auth_portal.download_package as download_package
from auth_portal.download_package import (
    DesktopExecutableNotFound,
    append_desktop_personalization,
    desktop_executable_bytes,
    desktop_executable_filename,
    desktop_executable_path,
    read_desktop_personalization,
)


class DownloadPackageTests(unittest.TestCase):
    def test_serves_executable_from_env_path(self):
        with TemporaryDirectory() as tmpdir:
            exe_path = Path(tmpdir) / "IELTSCambridge16Desktop.exe"
            exe_path.write_bytes(b"MZ fake exe")

            with patch.dict(os.environ, {"IELTS_DESKTOP_EXE_PATH": str(exe_path)}):
                self.assertEqual(desktop_executable_path(), exe_path)
                self.assertEqual(desktop_executable_filename(), exe_path.name)
                self.assertEqual(desktop_executable_bytes(), b"MZ fake exe")

    def test_rejects_missing_or_non_exe_artifact(self):
        with TemporaryDirectory() as tmpdir:
            text_path = Path(tmpdir) / "source.zip"
            text_path.write_bytes(b"not an exe")
            missing_path = Path(tmpdir) / "missing.exe"

            with patch.dict(os.environ, {"IELTS_DESKTOP_EXE_PATH": str(text_path)}):
                with patch.object(download_package, "DEFAULT_EXECUTABLE_PATHS", (missing_path,)):
                    with self.assertRaises(DesktopExecutableNotFound):
                        desktop_executable_path()

    def test_source_zip_builder_is_not_available(self):
        self.assertFalse(hasattr(download_package, "build_desktop_package_zip"))

    def test_personalization_payload_can_be_read_from_exe_overlay(self):
        with TemporaryDirectory() as tmpdir:
            exe_path = Path(tmpdir) / "IELTSCambridge16Desktop.exe"
            exe_path.write_bytes(
                append_desktop_personalization(
                    b"MZ fake exe",
                    {
                        "session_token": "desktop-token",
                        "email": "student@example.com",
                    },
                )
            )

            payload = read_desktop_personalization(exe_path)
            self.assertIsNotNone(payload)
            self.assertEqual(payload["version"], 1)
            self.assertEqual(payload["session_token"], "desktop-token")
            self.assertEqual(payload["email"], "student@example.com")


if __name__ == "__main__":
    unittest.main()
