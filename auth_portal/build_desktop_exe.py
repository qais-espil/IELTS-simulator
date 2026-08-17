from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
APP_SCRIPT = ROOT_DIR / "ielts_cambridge_16_app.py"
SPEAKING_DIR = ROOT_DIR / "speaking"
DEFAULT_APP_NAME = "IELTSCambridge16Desktop"

DATA_FILES = (
    ROOT_DIR / "cambridge-ielts-16-academic-listening-test-1-fixed-part4.py",
    ROOT_DIR / "cambridge-ielts-16-academic-listening-test-4-fixed.py",
    ROOT_DIR / "cambridge-ielts-16-academic-listening-test-1-15-20.jpg",
    ROOT_DIR / "cambridge-ielts-16-academic-listening-test-4-15-20.jpg",
)
DATA_DIRS = (
    ROOT_DIR / "IELTS_Cambridge_16",
    SPEAKING_DIR / "audio",
)
SPEAKING_WRAPPERS = tuple(
    SPEAKING_DIR / f"16 cam speaking test {test_number}.py"
    for test_number in range(1, 5)
)
HIDDEN_IMPORTS = (
    "auth_portal.api_client",
    "auth_portal.auth_service",
    "auth_portal.entrypoint_gate",
    "auth_portal.progress_client",
    "auth_portal.tkinter_client",
    "docx",
    "elevenlabs",
    "langchain_core.prompts",
    "numpy",
    "ollama",
    "openpyxl",
    "PIL",
    "PIL.Image",
    "pyttsx3",
    "requests",
    "ielts_report_utils",
    "overall_summary_report",
    "speaking_app",
    "speaking_audio_manifest",
    "speaking_feedback_table",
    "speaking_modal_client",
    "speaking_results_window",
    "speaking_submission_window",
    "speaking_ui_theme",
    "speaking_word_report",
    "sounddevice",
    "soundfile",
)
COLLECT_PACKAGES = (
    "docx",
    "openpyxl",
    "pyttsx3",
    "sounddevice",
    "soundfile",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build the IELTS Cambridge 16 Tkinter desktop app as a Windows .exe."
    )
    parser.add_argument("--name", default=DEFAULT_APP_NAME, help="Executable name without .exe.")
    parser.add_argument(
        "--dist-dir",
        default=str(ROOT_DIR / "dist"),
        help="Directory where PyInstaller writes the executable.",
    )
    parser.add_argument(
        "--portal-url",
        default=os.environ.get("IELTS_AUTH_PORTAL_URL")
        or os.environ.get("IELTS_WEBSITE_URL")
        or "http://localhost:8501",
        help="Streamlit portal URL baked into .env.desktop.",
    )
    parser.add_argument(
        "--api-url",
        default=os.environ.get("IELTS_AUTH_API_URL", ""),
        help="Hosted auth/progress API URL baked into .env.desktop.",
    )
    parser.add_argument(
        "--console",
        action="store_true",
        help="Keep a console window for debugging. Default build is windowed.",
    )
    return parser.parse_args()


def add_data_value(source: Path, destination: str) -> str:
    separator = ";" if os.name == "nt" else ":"
    return f"{source}{separator}{destination}"


def require_build_inputs() -> None:
    missing = [
        path
        for path in (APP_SCRIPT, *DATA_FILES, *DATA_DIRS, *SPEAKING_WRAPPERS)
        if not path.exists()
    ]
    if missing:
        formatted = "\n".join(f"- {path}" for path in missing)
        raise SystemExit(f"Cannot build. Required files are missing:\n{formatted}")


def write_desktop_env(portal_url: str, api_url: str) -> Path:
    env_dir = ROOT_DIR / "build" / "desktop_env"
    env_dir.mkdir(parents=True, exist_ok=True)
    env_path = env_dir / ".env.desktop"
    env_path.write_text(
        "# Generated during the Windows desktop build.\n"
        f"IELTS_AUTH_PORTAL_URL={portal_url.strip()}\n"
        f"IELTS_AUTH_API_URL={api_url.strip()}\n",
        encoding="utf-8",
    )
    return env_path


def pyinstaller_command(args: argparse.Namespace, env_path: Path) -> list[str]:
    dist_dir = Path(args.dist_dir).resolve()
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--name",
        args.name,
        "--distpath",
        str(dist_dir),
        "--workpath",
        str(ROOT_DIR / "build" / "pyinstaller"),
        "--specpath",
        str(ROOT_DIR / "build" / "pyinstaller-spec"),
        "--paths",
        str(ROOT_DIR),
        "--paths",
        str(SPEAKING_DIR),
    ]
    command.append("--console" if args.console else "--windowed")

    command.extend(["--add-data", add_data_value(env_path, ".")])
    for path in DATA_FILES:
        command.extend(["--add-data", add_data_value(path, ".")])
    for path in SPEAKING_WRAPPERS:
        command.extend(["--add-data", add_data_value(path, "speaking")])
    for path in DATA_DIRS:
        command.extend(["--add-data", add_data_value(path, path.name)])
    for import_name in HIDDEN_IMPORTS:
        command.extend(["--hidden-import", import_name])
    for package_name in COLLECT_PACKAGES:
        command.extend(["--collect-all", package_name])

    command.append(str(APP_SCRIPT))
    return command


def ensure_pyinstaller_available() -> None:
    try:
        import PyInstaller  # noqa: F401
    except ModuleNotFoundError as exc:
        raise SystemExit(
            "PyInstaller is not installed. Install it in your build environment with:\n"
            f"{sys.executable} -m pip install pyinstaller"
        ) from exc


def main() -> int:
    args = parse_args()
    require_build_inputs()
    ensure_pyinstaller_available()
    env_path = write_desktop_env(args.portal_url, args.api_url)
    command = pyinstaller_command(args, env_path)

    completed = subprocess.run(command, cwd=str(ROOT_DIR), check=False)
    if completed.returncode != 0:
        return completed.returncode

    exe_path = Path(args.dist_dir).resolve() / f"{args.name}.exe"
    print(f"Built desktop executable: {exe_path}")
    print("Deploy or publish this .exe for the Streamlit portal download.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
