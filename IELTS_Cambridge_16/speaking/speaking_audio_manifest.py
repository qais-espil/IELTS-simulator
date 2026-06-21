from __future__ import annotations

import csv
from pathlib import Path


def _split_part2_prompt(text: str) -> tuple[str, list[str]]:
    marker = "You should say:"
    if marker not in text:
        return text.strip(), []

    question, cue_text = text.split(marker, 1)
    cue_points = []
    for item in cue_text.split(";"):
        item = item.strip()
        if item:
            cue_points.append(item)
    return question.strip(), cue_points


def load_speaking_audio_manifest(script_path: str, test_number: int) -> tuple[dict, dict, list[str], dict]:
    audio_dir = Path(script_path).resolve().parent / "audio" / f"test{test_number}"
    manifest_path = audio_dir / "audio_manifest.csv"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Speaking audio manifest not found: {manifest_path}")

    rows = list(csv.DictReader(manifest_path.read_text(encoding="utf-8-sig").splitlines()))
    part_intros: dict[str, str] = {}
    qa_dict: dict[str, dict] = {}
    questions: list[str] = []
    audio_by_text: dict[str, str] = {}
    pending_topic_intro: dict[str, tuple[str, str]] = {}

    for row in rows:
        filename = (row.get("filename") or "").strip()
        prompt_type = (row.get("type") or "").strip()
        part = (row.get("part") or "").strip()
        text = (row.get("text") or "").strip()
        time_range = (row.get("time_range") or "").strip()
        audio_path = audio_dir / filename

        if not filename or not text:
            continue
        if not audio_path.exists():
            raise FileNotFoundError(f"Speaking audio file listed in manifest is missing: {audio_path}")

        audio_by_text[text] = str(audio_path)

        if prompt_type == "part_intro":
            part_intros[part] = text
        elif prompt_type == "topic_intro":
            pending_topic_intro[part] = (text, str(audio_path))
        elif prompt_type == "question":
            question_text, cue_points = _split_part2_prompt(text)
            entry = {
                "part": part,
                "time_range": time_range or "20-30 seconds",
                "audio_path": str(audio_path),
            }
            if cue_points:
                entry["cue_points"] = cue_points
            if part in pending_topic_intro:
                entry["intro"], entry["intro_audio_path"] = pending_topic_intro.pop(part)
            qa_dict[question_text] = entry
            questions.append(question_text)
            audio_by_text[question_text] = str(audio_path)

    for part in ("Part 1", "Part 2", "Part 3"):
        if part not in part_intros:
            raise ValueError(f"Manifest {manifest_path} is missing {part} intro audio.")
    if not questions:
        raise ValueError(f"Manifest {manifest_path} does not contain any speaking questions.")

    return part_intros, qa_dict, questions, audio_by_text
