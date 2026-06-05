"""Resolve Cambridge IELTS 16 listening map image paths inside the repo."""

from __future__ import annotations

from pathlib import Path

LISTENING_DIR = Path(__file__).resolve().parent
REPO_ROOT = LISTENING_DIR.parent.parent
IMAGES_ROOT = LISTENING_DIR / "images"


def _candidates(test_number: int) -> list[Path]:
    filename = f"cambridge-ielts-16-academic-listening-test-{test_number}-15-20.jpg"
    return [
        IMAGES_ROOT / filename,
        REPO_ROOT / filename,
    ]


def resolve_map_image(test_number: int) -> str:
    for candidate in _candidates(test_number):
        if candidate.is_file():
            return str(candidate)
    return str(_candidates(test_number)[0])
