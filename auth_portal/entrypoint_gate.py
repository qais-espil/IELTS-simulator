from __future__ import annotations

import os
from pathlib import Path
from typing import Any

try:
    from .tkinter_client import require_desktop_access
except ImportError:  # pragma: no cover - supports running from auth_portal directly
    from tkinter_client import require_desktop_access


_BYPASS_VALUES = {"1", "true", "yes", "on"}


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
