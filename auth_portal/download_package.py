from __future__ import annotations

import json
import os
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parents[1]
EXECUTABLE_ENV_VAR = "IELTS_DESKTOP_EXE_PATH"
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


def desktop_executable_help() -> str:
    default_locations = ", ".join(str(path) for path in DEFAULT_EXECUTABLE_PATHS)
    return (
        "Build the Windows desktop app first with auth_portal/build_desktop_exe.py, "
        f"place {DEFAULT_EXECUTABLE_NAME} in one of these locations: {default_locations}, "
        f"or set {EXECUTABLE_ENV_VAR} to the full .exe path."
    )


def desktop_executable_path() -> Path:
    for path in _candidate_paths():
        if _is_executable_file(path):
            return path
    raise DesktopExecutableNotFound(desktop_executable_help())


def desktop_executable_filename(path: Path | None = None) -> str:
    return (path or desktop_executable_path()).name


def desktop_executable_bytes(path: Path | None = None) -> bytes:
    return (path or desktop_executable_path()).read_bytes()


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
