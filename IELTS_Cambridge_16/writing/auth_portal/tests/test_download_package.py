from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import unittest
from unittest.mock import patch
import zipfile

import auth_portal.download_package as download_package
from auth_portal.download_package import (
    DOWNLOAD_FOLDER_NAME,
    DesktopExecutableNotFound,
    append_desktop_personalization,
    build_desktop_download_zip,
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

    def test_serves_executable_from_url_when_no_local_exe_exists(self):
        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, traceback):
                return False

            def read(self):
                return b"MZ fake remote exe"

        with TemporaryDirectory() as tmpdir:
            missing_path = Path(tmpdir) / "missing.exe"
            url = "https://example.com/releases/IELTSCambridge16Desktop.exe"

            with patch.dict(os.environ, {"IELTS_DESKTOP_EXE_URL": url}, clear=True):
                with patch.object(download_package, "DEFAULT_EXECUTABLE_PATHS", (missing_path,)):
                    with patch("urllib.request.urlopen", return_value=FakeResponse()):
                        self.assertEqual(desktop_executable_filename(), "IELTSCambridge16Desktop.exe")
                        self.assertEqual(desktop_executable_bytes(), b"MZ fake remote exe")

    def test_rejects_missing_or_non_exe_artifact(self):
        with TemporaryDirectory() as tmpdir:
            text_path = Path(tmpdir) / "source.zip"
            text_path.write_bytes(b"not an exe")
            missing_path = Path(tmpdir) / "missing.exe"

            with patch.dict(os.environ, {"IELTS_DESKTOP_EXE_PATH": str(text_path)}):
                with patch.object(download_package, "DEFAULT_EXECUTABLE_PATHS", (missing_path,)):
                    with self.assertRaises(DesktopExecutableNotFound):
                        desktop_executable_path()

    def test_download_zip_contains_app_folder_exe_and_answers_folder(self):
        package_bytes = build_desktop_download_zip(
            b"MZ fake exe",
            executable_name="IELTSCambridge16Desktop.exe",
        )

        with zipfile.ZipFile(BytesIO(package_bytes)) as package:
            names = set(package.namelist())
            self.assertIn(f"{DOWNLOAD_FOLDER_NAME}/IELTSCambridge16Desktop.exe", names)
            self.assertIn(f"{DOWNLOAD_FOLDER_NAME}/answers/", names)
            self.assertEqual(
                package.read(f"{DOWNLOAD_FOLDER_NAME}/IELTSCambridge16Desktop.exe"),
                b"MZ fake exe",
            )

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
