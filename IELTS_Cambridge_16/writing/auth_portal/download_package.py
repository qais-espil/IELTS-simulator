from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parents[1]
EXECUTABLE_ENV_VAR = "IELTS_DESKTOP_EXE_PATH"
EXECUTABLE_URL_ENV_VAR = "IELTS_DESKTOP_EXE_URL"
DEFAULT_EXECUTABLE_NAME = "IELTSCambridge16Desktop.exe"
DEFAULT_EXECUTABLE_PATHS = (
    ROOT_DIR / "dist" / DEFAULT_EXECUTABLE_NAME,
    ROOT_DIR / "auth_portal" / "downloads" / DEFAULT_EXECUTABLE_NAME,
)
EXECUTABLE_MIME_TYPE = "application/vnd.microsoft.portable-executable"
DOWNLOAD_PACKAGE_MIME_TYPE = "application/zip"
DOWNLOAD_FOLDER_NAME = "ielts-simulator"
DOWNLOAD_PACKAGE_NAME = f"{DOWNLOAD_FOLDER_NAME}.zip"
PERSONALIZATION_MARKER = b"\n--IELTS-DESKTOP-CONFIG-V1--\n"


class DesktopExecutableNotFound(FileNotFoundError):
    """Raised when the portal has no desktop executable to serve."""


def _env_executable_path() -> Path | None:
    value = os.environ.get(EXECUTABLE_ENV_VAR, "").strip().strip('"').strip("'")
    if not value:
        return None
    return Path(value).expanduser()


def _candidate_paths() -> list[Path]:
    env_path = _env_executable_path()
    paths = [env_path] if env_path is not None else []
    paths.extend(DEFAULT_EXECUTABLE_PATHS)
    return paths


def _is_executable_file(path: Path) -> bool:
    return path.suffix.lower() == ".exe" and path.exists() and path.is_file()


def _env_executable_url() -> str | None:
    value = os.environ.get(EXECUTABLE_URL_ENV_VAR, "").strip().strip('"').strip("'")
    if not value:
        return None
    return value


def _filename_from_url(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    name = Path(urllib.parse.unquote(parsed.path)).name
    if name.lower().endswith(".exe"):
        return name
    return DEFAULT_EXECUTABLE_NAME


def _download_executable_from_url(url: str) -> bytes:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "IELTS-Simulator-Streamlit-Portal"},
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = response.read()
    except (OSError, urllib.error.URLError) as exc:
        raise DesktopExecutableNotFound(
            f"Could not download the desktop executable from {EXECUTABLE_URL_ENV_VAR}: {exc}"
        ) from exc

    if not data.startswith(b"MZ"):
        raise DesktopExecutableNotFound(
            f"{EXECUTABLE_URL_ENV_VAR} did not return a Windows .exe file."
        )
    return data


def desktop_executable_help() -> str:
    default_locations = ", ".join(str(path) for path in DEFAULT_EXECUTABLE_PATHS)
    return (
        "Build the Windows desktop app first with auth_portal/build_desktop_exe.py, "
        f"place {DEFAULT_EXECUTABLE_NAME} in one of these locations: {default_locations}, "
        f"set {EXECUTABLE_ENV_VAR} to the full .exe path, or set "
        f"{EXECUTABLE_URL_ENV_VAR} to a direct .exe download URL."
    )


def desktop_executable_path() -> Path:
    for path in _candidate_paths():
        if _is_executable_file(path):
            return path
    raise DesktopExecutableNotFound(desktop_executable_help())


def desktop_executable_filename(path: Path | None = None) -> str:
    if path is not None:
        return path.name
    try:
        return desktop_executable_path().name
    except DesktopExecutableNotFound:
        url = _env_executable_url()
        if url:
            return _filename_from_url(url)
        raise


def desktop_executable_bytes(path: Path | None = None) -> bytes:
    if path is not None:
        return path.read_bytes()
    try:
        return desktop_executable_path().read_bytes()
    except DesktopExecutableNotFound:
        url = _env_executable_url()
        if url:
            return _download_executable_from_url(url)
        raise


def build_desktop_download_zip(
    executable_bytes: bytes,
    *,
    executable_name: str = DEFAULT_EXECUTABLE_NAME,
) -> bytes:
    """Return a zip containing the expected extracted desktop app folder."""
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as package:
        package.writestr(f"{DOWNLOAD_FOLDER_NAME}/{executable_name}", executable_bytes)
        package.writestr(f"{DOWNLOAD_FOLDER_NAME}/answers/", b"")
    return buffer.getvalue()


def append_desktop_personalization(
    executable_bytes: bytes,
    payload: dict[str, Any],
) -> bytes:
    clean_payload = {
        "version": 1,
        **payload,
    }
    payload_bytes = json.dumps(
        clean_payload,
        ensure_ascii=True,
        separators=(",", ":"),
        sort_keys=True,
    ).encode("utf-8")
    return executable_bytes + PERSONALIZATION_MARKER + payload_bytes


def read_desktop_personalization(executable_path: Path) -> dict[str, Any] | None:
    try:
        data = executable_path.read_bytes()
    except OSError:
        return None

    marker_index = data.rfind(PERSONALIZATION_MARKER)
    if marker_index < 0:
        return None

    payload_bytes = data[marker_index + len(PERSONALIZATION_MARKER) :]
    if not payload_bytes:
        return None

    try:
        payload = json.loads(payload_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    if not isinstance(payload, dict) or payload.get("version") != 1:
        return None
    return payload
