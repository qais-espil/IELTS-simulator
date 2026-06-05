"""Resolve Cambridge IELTS 16 listening audio paths inside the repo."""

from __future__ import annotations

from pathlib import Path

LISTENING_DIR = Path(__file__).resolve().parent
REPO_ROOT = LISTENING_DIR.parent.parent
AUDIO_ROOT = LISTENING_DIR / "audio"


def _candidates(test_number: int, part: int) -> list[Path]:
    return [
        AUDIO_ROOT / f"cambridge_ielts_16_test_{test_number}" / f"Test {test_number} Part {part}.mp3",
        REPO_ROOT / "audio" / f"cambridge-ielts-16-academic-listening-{test_number}-audio-{part}.mp3",
        REPO_ROOT / "audios" / f"Test {test_number} Part {part}.mp3",
    ]


def resolve_part_audio(test_number: int, part: int) -> str:
    for candidate in _candidates(test_number, part):
        if candidate.is_file():
            return str(candidate)
    return str(_candidates(test_number, part)[0])


def build_audio_files(test_number: int) -> dict[int, str]:
    return {part: resolve_part_audio(test_number, part) for part in range(1, 5)}
