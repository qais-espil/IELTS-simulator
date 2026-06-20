from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

try:
    from .tkinter_client import require_desktop_access
except ImportError:  # pragma: no cover - supports running from auth_portal directly
    from tkinter_client import require_desktop_access


_BYPASS_VALUES = {"1", "true", "yes", "on"}


def _project_env_path(entrypoint: str | os.PathLike[str] | None = None) -> Path | None:
    if getattr(sys, "frozen", False):
        return None

    search_start = Path(entrypoint).resolve().parent if entrypoint else Path.cwd().resolve()
    for parent in (search_start, *search_start.parents):
        if (parent / "auth_portal").is_dir():
            env_path = parent / ".env"
            return env_path if env_path.is_file() else None
    return None


def _load_project_env(entrypoint: str | os.PathLike[str] | None = None) -> None:
    env_path = _project_env_path(entrypoint)
    if env_path is None:
        return

    for raw_line in env_path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def guard_entrypoint(
    *,
    entrypoint: str | os.PathLike[str] | None = None,
    app_name: str = "IELTS Simulator",
    action: str | None = None,
    metadata: dict[str, Any] | None = None,
    consume_use: bool = True,
) -> dict[str, Any] | None:
    """Require auth before direct simulator entry points start.

    Set IELTS_AUTH_DISABLE_GATE=1 only for local development or automated tests.
    Do not set that variable in production builds.
    """
    _load_project_env(entrypoint)

    if os.environ.get("IELTS_AUTH_DISABLE_GATE", "").strip().lower() in _BYPASS_VALUES:
        return {
            "launch_granted": True,
            "email": "local-dev",
            "reason": "Auth gate disabled by IELTS_AUTH_DISABLE_GATE.",
        }

    entrypoint_path = Path(entrypoint).resolve() if entrypoint else None
    action_name = action or (entrypoint_path.stem if entrypoint_path else "ielts_app_launch")
    merged_metadata = dict(metadata or {})
    if entrypoint_path is not None:
        merged_metadata.setdefault("entrypoint", str(entrypoint_path))

    return require_desktop_access(
        app_name=app_name,
        action=action_name,
        metadata=merged_metadata,
        consume_use=consume_use,
    )
