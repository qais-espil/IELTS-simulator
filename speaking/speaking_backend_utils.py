from __future__ import annotations

import csv
import json
import math
import os
import re
import shutil
import time
import zipfile
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Iterable

import numpy as np
import pandas as pd
import requests
import soundfile as sf

from speaking_prompts import (
    ARTIFACT_CLEANUP_PROMPT,
    BAND_MATCHER_PROMPT,
    FINAL_SUMMARY_PROMPT,
    PART_CONTENT_TEMPLATES,
    PART_LANGUAGE_TEMPLATES,
    PER_ANSWER_JSON_PROMPT,
    PROOFREAD_PROMPT,
    TTS_SUMMARY_PROMPT,
    rubric_json,
)

FILLERS = {"uh", "um", "er", "erm", "ah", "hmm", "eh"}
_TTS_MODEL: Any | None = None
AUDIO_EVENT_PATTERN = re.compile(r"(?:\([^)]*\)|\[[^\]]*\])")


def json_safe(value: Any) -> Any:
    """Convert pandas/numpy values and non-finite floats to strict JSON data."""
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        number = float(value)
        return number if math.isfinite(number) else None
    if isinstance(value, dict):
        return {str(key): json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [json_safe(item) for item in value]
    if isinstance(value, Path):
        return str(value)
    try:
        if pd.isna(value):
            return None
    except Exception:
        pass
    return str(value)


def utc_now_iso() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).isoformat()


def write_json(path: str | Path, payload: Any) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".tmp")
    temporary.write_text(json.dumps(json_safe(payload), ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    temporary.replace(destination)
    return destination


def read_json(path: str | Path, default: Any = None) -> Any:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:
        return default


def normalize_word(value: Any) -> str:
    return re.sub(r"[^a-z']+", "", str(value or "").lower().replace("’", "'"))


def count_fillers_from_transcript(transcript: str) -> dict[str, Any]:
    words = re.findall(r"[A-Za-z']+", AUDIO_EVENT_PATTERN.sub(" ", transcript or ""))
    normalized = [normalize_word(word) for word in words]
    counts = {token: normalized.count(token) for token in sorted(FILLERS)}
    total = sum(counts.values())
    return {
        "total": total,
        "counts": {key: value for key, value in counts.items() if value},
        "lexical_word_count": sum(1 for word in normalized if word and word not in FILLERS),
    }


def clean_for_proofread(transcript: str) -> str:
    text = AUDIO_EVENT_PATTERN.sub(" ", transcript or "")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _request_error(response: requests.Response, service: str) -> RuntimeError:
    body = response.text[:4000]
    return RuntimeError(
        f"{service} request failed with HTTP {response.status_code}.\n{body}"
    )


def transcribe_with_elevenlabs(audio_path: str | Path) -> dict[str, Any]:
    """Transcribe one answer with ElevenLabs Scribe v2."""

    api_key = os.environ.get("ELEVEN_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("ELEVEN_API_KEY is missing from the Modal secret.")

    path = Path(audio_path)
    started = time.monotonic()
    with path.open("rb") as handle:
        response = requests.post(
            "https://api.elevenlabs.io/v1/speech-to-text",
            headers={"xi-api-key": api_key},
            files={"file": (path.name, handle, "audio/wav")},
            data={"model_id": "scribe_v2"},
            timeout=900,
        )
    if not response.ok:
        raise _request_error(response, "ElevenLabs")
    payload = response.json()
    transcript = str(payload.get("text") or "").strip()
    return {
        "text": transcript,
        "language_code": payload.get("language_code"),
        "language_probability": payload.get("language_probability"),
        "words": payload.get("words") or [],
        "raw": payload,
        "seconds": round(time.monotonic() - started, 3),
    }


def ollama_chat(
    system_prompt: str,
    user_prompt: str,
    *,
    model: str | None = None,
    timeout: float = 900.0,
) -> str:
    api_key = os.environ.get("OLLAMA_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OLLAMA_API_KEY is missing from the Modal secret.")
    endpoint = os.environ.get("OLLAMA_URL", "https://ollama.com/api/chat").strip()
    model_name = model or os.environ.get("OLLAMA_MODEL", "gpt-oss:120b").strip()

    response = requests.post(
        endpoint,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model_name,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
        },
        timeout=timeout,
    )
    if not response.ok:
        raise _request_error(response, "Ollama Cloud")
    payload = response.json()
    message = payload.get("message")
    if isinstance(message, dict) and message.get("content"):
        return str(message["content"]).strip()
    choices = payload.get("choices")
    if isinstance(choices, list) and choices:
        try:
            return str(choices[0]["message"]["content"]).strip()
        except Exception:
            pass
    raise RuntimeError(
        "Ollama Cloud returned HTTP 200 but no assistant content was found."
    )


def extract_json_object(text: str) -> dict[str, Any]:
    candidate = (text or "").strip()
    candidate = re.sub(r"^```(?:json)?\s*", "", candidate, flags=re.I)
    candidate = re.sub(r"\s*```$", "", candidate)
    try:
        value = json.loads(candidate)
        if isinstance(value, dict):
            return value
    except json.JSONDecodeError:
        pass

    start = candidate.find("{")
    if start < 0:
        raise ValueError("No JSON object was found in the model response.")
    depth = 0
    in_string = False
    escaped = False
    for index in range(start, len(candidate)):
        char = candidate[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                value = json.loads(candidate[start : index + 1])
                if not isinstance(value, dict):
                    raise ValueError("Model JSON was not an object.")
                return value
    raise ValueError("The model response contained an incomplete JSON object.")


def parse_artifact_indexes(markdown: str) -> list[int]:
    """Read numeric indexes from section 2 of the cleanup response."""

    section = re.search(
        r"(?is)(?:^|\n)\s*(?:#{1,6}\s*)?\**\s*2\.\s*Likely\s+ASR\s*/\s*alignment\s+artefacts?\s*\**\s*(.*?)(?=(?:^|\n)\s*(?:#{1,6}\s*)?\**\s*3\.\s*Word[-\s]?stress\s+observations|\Z)",
        markdown or "",
    )
    if not section:
        return []
    indexes: list[int] = []
    for line in section.group(1).splitlines():
        stripped = line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if cells and re.fullmatch(r"\d+", cells[0]):
            indexes.append(int(cells[0]))
    return sorted(set(indexes))


def _copy_report_files(raw_dir: Path, clean_dir: Path) -> None:
    clean_dir.mkdir(parents=True, exist_ok=True)
    for name in (
        "full_pronunciation_report.json",
        "intonation_report.json",
        "full_syllable_report.csv",
        "full_phone_report.csv",
    ):
        source = raw_dir / name
        if source.exists():
            shutil.copy2(source, clean_dir / name)


def clean_hmamba_reports(raw_dir: str | Path, clean_dir: str | Path) -> dict[str, Any]:
    """Use Ollama to remove likely ASR/alignment artefacts.

    Filler rows remain in the cleaned word table because they are valid fluency
    evidence.  The report analyser itself excludes them from pronunciation and
    word-stress error lists.
    """

    raw = Path(raw_dir)
    clean = Path(clean_dir)
    clean.mkdir(parents=True, exist_ok=True)
    source_csv = raw / "full_word_report.csv"
    if not source_csv.exists():
        raise FileNotFoundError(f"Missing HMamba word report: {source_csv}")

    words = pd.read_csv(source_csv).fillna("")
    if words.empty or "word_index" not in words.columns:
        _copy_report_files(raw, clean)
        words.to_csv(clean / "full_word_report.csv", index=False)
        return {
            "analysis": "No word rows were available for artifact cleaning.",
            "artifact_indexes": [],
            "original_rows": int(len(words)),
            "removed_rows": 0,
            "cleaned_rows": int(len(words)),
        }

    status = words.get("word_status", pd.Series([""] * len(words))).astype(str)
    scores = pd.to_numeric(
        words.get("pronunciation_score_proxy", pd.Series([1.0] * len(words))),
        errors="coerce",
    ).fillna(1.0)
    stress = pd.to_numeric(
        words.get("word_stress_ok", pd.Series([1] * len(words))),
        errors="coerce",
    ).fillna(1)
    normalized_words = words.get("word", pd.Series([""] * len(words))).map(normalize_word)
    filler_mask = normalized_words.isin(FILLERS)
    suspect = words[
        ((status.str.lower() != "ok") | (scores < 0.90) | (stress == 0))
        & ~filler_mask
    ].copy()

    records = suspect.astype(str).to_dict(orient="records")
    if records:
        response = ollama_chat(
            "You are a conservative pronunciation-report quality reviewer.",
            ARTIFACT_CLEANUP_PROMPT.format(
                json_text=json.dumps(records, ensure_ascii=False, indent=2)
            ),
        )
        artifact_indexes = parse_artifact_indexes(response)
    else:
        response = (
            "1. Genuine pronunciation problems\nNone detected.\n\n"
            "2. Likely ASR / alignment artefacts\n"
            "| word_index | word (reference) | ASR status / note |\n"
            "| ---------: | ---------------- | ----------------- |\n\n"
            "3. Word-stress observations\nNo suspect rows.\n\n"
            "4. Estimated IELTS Pronunciation band\nInsufficient evidence for a per-answer estimate."
        )
        artifact_indexes = []

    numeric_indexes = pd.to_numeric(words["word_index"], errors="coerce")
    # Never remove genuine hesitation tokens. They remain useful evidence for
    # Fluency & Coherence and are excluded from pronunciation-error lists by
    # the report analyzer.
    mask = numeric_indexes.isin(artifact_indexes) & ~filler_mask
    removed = words[mask].copy()
    cleaned = words[~mask].copy()

    removed.to_csv(clean / "removed_asr_alignment_artifacts.csv", index=False)
    cleaned.to_csv(clean / "full_word_report.csv", index=False)
    _copy_report_files(raw, clean)
    (clean / "ielts_artifact_analysis.md").write_text(response, encoding="utf-8")
    write_json(clean / "asr_alignment_artifact_indexes.json", artifact_indexes)

    return {
        "analysis": response,
        "artifact_indexes": artifact_indexes,
        "original_rows": int(len(words)),
        "removed_rows": int(len(removed)),
        "cleaned_rows": int(len(cleaned)),
    }


def build_part_context(transcripts: list[dict[str, Any]]) -> dict[str, str]:
    parts = {"Part 1": [], "Part 2": [], "Part 3": []}
    for item in sorted(transcripts, key=lambda value: int(value.get("answer_index", 0))):
        part = str(item.get("part") or "Part 1")
        question = str(item.get("question") or "")
        transcript = str(item.get("transcript") or "")
        if part not in parts:
            parts[part] = []
        parts[part].append(f"Question: {question}\nCandidate answer: {transcript}")
    return {part: "\n\n".join(items) for part, items in parts.items()}


def fallback_answer_feedback(
    part: str,
    transcript: str,
    metrics: dict[str, Any],
) -> dict[str, str]:
    filler_info = count_fillers_from_transcript(transcript)
    flow = metrics.get("flow") or {}
    pronunciation = metrics.get("pronunciation") or {}
    grammar = (
        "Automated grammar feedback was unavailable. Review sentence completeness, "
        "verb forms, articles, agreement, and the accuracy of complex clauses."
    )
    fluency = (
        f"The recorded answer contains {filler_info['total']} recognised filler sound(s). "
        f"Estimated speaking rate: {float(flow.get('wpm') or 0):.0f} words per minute. "
        "Use short silent planning pauses and link ideas clearly."
    )
    lexical = (
        "Automated lexical feedback was unavailable. Check repetition, collocation, "
        "precision, paraphrasing, and whether the vocabulary suits the topic."
    )
    pron = (
        f"The cleaned pronunciation evidence contained "
        f"{len(pronunciation.get('problem_words') or [])} possible problem word(s). "
        "Review the detailed HMamba report before drawing a firm conclusion."
    )
    return {
        "content_feedback": f"The answer was recorded for {part}. Check that it directly and fully answers the question.",
        "fluency_coherence": fluency,
        "lexical_resource": lexical,
        "grammar": grammar,
        "pronunciation": pron,
        "short_feedback": f"Fluency: {fluency} Vocabulary: {lexical} Grammar: {grammar} Pronunciation: {pron}",
        "proofread_version": clean_for_proofread(transcript),
    }


def generate_answer_feedback(
    *,
    part: str,
    question: str,
    transcript: str,
    cumulative_part_transcript: str,
    pronunciation_evidence: dict[str, Any],
) -> dict[str, str]:
    part = part if part in PART_CONTENT_TEMPLATES else "Part 1"
    content_prompt = PART_CONTENT_TEMPLATES[part].format(
        candidate_transcript=cumulative_part_transcript
    )
    language_prompt = PART_LANGUAGE_TEMPLATES[part].format(
        candidate_transcript=cumulative_part_transcript
    )
    prompt = PER_ANSWER_JSON_PROMPT.format(
        question=question,
        answer_transcript=transcript,
        content_prompt=content_prompt,
        language_prompt=language_prompt,
        pronunciation_evidence=json.dumps(
            json_safe(pronunciation_evidence), ensure_ascii=False, indent=2, allow_nan=False
        ),
        proofread_instruction=PROOFREAD_PROMPT.format(
            candidate_transcript=clean_for_proofread(transcript)
        ),
    )
    raw = ollama_chat(
        "You are an IELTS speaking examiner. Follow the requested JSON schema exactly.",
        prompt,
    )
    payload = extract_json_object(raw)
    fallback = fallback_answer_feedback(
        part, transcript, pronunciation_evidence.get("metrics", pronunciation_evidence)
    )
    output: dict[str, str] = {}
    for key in (
        "content_feedback",
        "fluency_coherence",
        "lexical_resource",
        "grammar",
        "pronunciation",
        "short_feedback",
        "proofread_version",
    ):
        value = str(payload.get(key) or "").strip()
        output[key] = value or fallback[key]
    return output


def generate_original_overall_summary(answer_results: list[dict[str, Any]]) -> str:
    blocks: dict[str, list[str]] = {
        "part1_content": [],
        "part1_language": [],
        "part2_content": [],
        "part2_language": [],
        "part3_content": [],
        "part3_language": [],
    }
    for item in answer_results:
        part_number = str(item.get("part") or "Part 1")[-1]
        feedback = item.get("feedback") or {}
        blocks[f"part{part_number}_content"].append(
            str(feedback.get("content_feedback") or "")
        )
        language = "\n".join(
            str(feedback.get(key) or "")
            for key in (
                "fluency_coherence",
                "lexical_resource",
                "grammar",
            )
        )
        blocks[f"part{part_number}_language"].append(language)
    rendered = FINAL_SUMMARY_PROMPT.format(
        **{key: "\n\n".join(value) for key, value in blocks.items()}
    )
    return ollama_chat(
        "You are an IELTS examiner. Produce a concise overall report.", rendered
    )


def _bounded_band(value: Any) -> int:
    try:
        return max(0, min(9, int(round(float(value)))))
    except Exception:
        return 0


def round_half_band(value: float) -> float:
    return float(
        (Decimal(str(value)) * Decimal("2")).quantize(
            Decimal("1"), rounding=ROUND_HALF_UP
        )
        / Decimal("2")
    )


def fallback_band_result(answer_results: list[dict[str, Any]]) -> dict[str, Any]:
    if not answer_results or not any(str(item.get("transcript") or "").strip() for item in answer_results):
        bands = {key: {"band": 0, "evidence": [], "advice": "Complete the test with rateable spoken answers."} for key in ("fluency_coherence", "lexical_resource", "grammar", "pronunciation")}
        return {**bands, "strengths": [], "weaknesses": ["No rateable spoken answers were available."], "actionable_suggestions": ["Complete the speaking test with audible answers."]}

    flow_scores: list[float] = []
    pron_scores: list[float] = []
    for answer in answer_results:
        metrics = answer.get("pronunciation_metrics") or {}
        flow = metrics.get("flow") or {}
        pron = metrics.get("pronunciation") or {}
        if flow.get("score") is not None:
            flow_scores.append(float(flow["score"]))
        if pron.get("overall") is not None:
            pron_scores.append(float(pron["overall"]))
    flow_band = _bounded_band(round((sum(flow_scores) / len(flow_scores)) * 9)) if flow_scores else 5
    pron_band = _bounded_band(round((sum(pron_scores) / len(pron_scores)) * 9)) if pron_scores else 5
    return {
        "fluency_coherence": {"band": flow_band, "evidence": ["Fallback estimate from acoustic fluency metrics."], "advice": "Review pauses, fillers, repetition and topic development."},
        "lexical_resource": {"band": 5, "evidence": ["Language-model band matching was unavailable."], "advice": "Broaden vocabulary, collocations and paraphrasing."},
        "grammar": {"band": 5, "evidence": ["Language-model band matching was unavailable."], "advice": "Improve complex structures while keeping sentences accurate."},
        "pronunciation": {"band": pron_band, "evidence": ["Fallback estimate from cleaned pronunciation metrics."], "advice": "Practice the identified word-stress and clarity issues."},
        "strengths": ["The complete test was processed and acoustic evidence was preserved."],
        "weaknesses": ["The full rubric matcher was unavailable, so some bands are conservative fallbacks."],
        "actionable_suggestions": ["Practice timed answers.", "Review repeated grammar errors.", "Shadow clear native speech for stress and rhythm."],
    }


def generate_band_result(answer_results: list[dict[str, Any]]) -> dict[str, Any]:
    evidence_answers = []
    for item in answer_results:
        feedback = item.get("feedback") or {}
        metrics = item.get("pronunciation_metrics") or {}
        evidence_answers.append(
            {
                "answer_index": item.get("answer_index"),
                "part": item.get("part"),
                "question": item.get("question"),
                "transcript": str(item.get("transcript") or "")[:3000],
                "content_feedback": str(feedback.get("content_feedback") or "")[:1600],
                "fluency_coherence": str(feedback.get("fluency_coherence") or "")[:1600],
                "lexical_resource": str(feedback.get("lexical_resource") or "")[:1600],
                "grammar": str(feedback.get("grammar") or "")[:1600],
                "pronunciation": str(feedback.get("pronunciation") or "")[:1600],
                "acoustic_metrics": metrics,
            }
        )
    prompt = BAND_MATCHER_PROMPT.format(
        rubric_json=rubric_json(),
        evidence_json=json.dumps(json_safe(evidence_answers), ensure_ascii=False, indent=2, allow_nan=False),
    )
    raw = ollama_chat(
        "You are an IELTS speaking band matcher. Return valid JSON only.", prompt
    )
    parsed = extract_json_object(raw)
    fallback = fallback_band_result(answer_results)
    output: dict[str, Any] = {}
    for key in ("fluency_coherence", "lexical_resource", "grammar", "pronunciation"):
        item = parsed.get(key) if isinstance(parsed.get(key), dict) else {}
        output[key] = {
            "band": _bounded_band(item.get("band", fallback[key]["band"])),
            "evidence": [str(v) for v in (item.get("evidence") or fallback[key]["evidence"])][:8],
            "advice": str(item.get("advice") or fallback[key]["advice"]).strip(),
        }
    for key in ("strengths", "weaknesses", "actionable_suggestions"):
        values = parsed.get(key)
        if not isinstance(values, list):
            values = fallback[key]
        output[key] = [str(value).strip() for value in values if str(value).strip()][:10]
    return output


def calculate_overall_band(band_result: dict[str, Any]) -> float:
    bands = [
        _bounded_band((band_result.get(key) or {}).get("band"))
        for key in ("fluency_coherence", "lexical_resource", "grammar", "pronunciation")
    ]
    return round_half_band(sum(bands) / 4.0)


def make_long_overall_report(
    band_result: dict[str, Any],
    overall_band: float,
    original_summary: str,
) -> str:
    labels = {
        "fluency_coherence": "Fluency and Coherence",
        "lexical_resource": "Lexical Resource",
        "grammar": "Grammatical Range and Accuracy",
        "pronunciation": "Pronunciation",
    }
    lines = [
        "IELTS SPEAKING ASSESSMENT",
        "=" * 32,
        f"Overall Speaking Band: {overall_band:g}",
        "",
    ]
    for key, label_name in labels.items():
        criterion = band_result.get(key) or {}
        lines.extend(
            [
                f"{label_name}: Band {criterion.get('band', 0)}",
                "Evidence:",
                *[f"- {item}" for item in criterion.get("evidence") or []],
                "Advice:",
                str(criterion.get("advice") or ""),
                "",
            ]
        )
    lines.extend(["Whole-test summary", "-" * 18, original_summary.strip(), ""])
    lines.append("Strengths")
    lines.extend(f"- {item}" for item in band_result.get("strengths") or [])
    lines.append("")
    lines.append("Weaknesses")
    lines.extend(f"- {item}" for item in band_result.get("weaknesses") or [])
    lines.append("")
    lines.append("Actionable suggestions")
    lines.extend(f"- {item}" for item in band_result.get("actionable_suggestions") or [])
    return "\n".join(lines).strip() + "\n"


def deterministic_spoken_summary(
    band_result: dict[str, Any], overall_band: float
) -> str:
    bands = {
        key: (band_result.get(key) or {}).get("band", 0)
        for key in ("fluency_coherence", "lexical_resource", "grammar", "pronunciation")
    }
    strengths = "; ".join((band_result.get("strengths") or [])[:2])
    weaknesses = "; ".join((band_result.get("weaknesses") or [])[:2])
    actions = "; ".join((band_result.get("actionable_suggestions") or [])[:3])
    return (
        f"Your estimated IELTS Speaking band is {overall_band:g}. "
        f"Your Fluency and Coherence band is {bands['fluency_coherence']}, "
        f"Lexical Resource is {bands['lexical_resource']}, "
        f"Grammatical Range and Accuracy is {bands['grammar']}, and "
        f"Pronunciation is {bands['pronunciation']}. "
        f"Your main strengths are: {strengths or 'you completed the full test and communicated your ideas'}. "
        f"The main areas to improve are: {weaknesses or 'developing more consistent control across the four criteria'}. "
        f"Your priorities are: {actions or 'practice timed answers, review repeated language errors, and work on stress and rhythm'}."
    )


def generate_spoken_summary(result_payload: dict[str, Any]) -> str:
    # Keep the TTS-summary prompt compact. The complete per-answer evidence is
    # already preserved in the long report and CSV/JSON outputs, and sending it
    # all again would add cost without improving a 2-3 minute spoken summary.
    compact = {
        "overall_band": result_payload.get("overall_band"),
        "bands": result_payload.get("bands") or {},
        "strengths": result_payload.get("strengths") or [],
        "weaknesses": result_payload.get("weaknesses") or [],
        "actionable_suggestions": result_payload.get("actionable_suggestions") or [],
        "partwise_summary": str(result_payload.get("original_partwise_summary") or "")[:5000],
    }
    try:
        text = ollama_chat(
            "You write concise spoken IELTS feedback for text-to-speech.",
            TTS_SUMMARY_PROMPT.format(
                result_json=json.dumps(
                    json_safe(compact), ensure_ascii=False, indent=2, allow_nan=False
                )
            ),
        )
        text = re.sub(r"[*#•]+", " ", text)
        return re.sub(r"\s+", " ", text).strip()
    except Exception:
        return deterministic_spoken_summary(
            result_payload.get("bands") or {},
            float(result_payload.get("overall_band") or 0),
        )


def split_tts_text(text: str, max_chars: int = 750) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    chunks: list[str] = []
    current = ""
    for sentence in sentences:
        if not sentence:
            continue
        proposed = f"{current} {sentence}".strip()
        if current and len(proposed) > max_chars:
            chunks.append(current)
            current = sentence
        else:
            current = proposed
    if current:
        chunks.append(current)
    return chunks or [text.strip()]


def generate_tts_wav(text: str, output_path: str | Path, voice: str = "Jasper") -> Path:
    from kittentts import KittenTTS

    global _TTS_MODEL
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    model_name = os.environ.get("KITTENTTS_MODEL", "KittenML/kitten-tts-mini-0.8")
    if _TTS_MODEL is None:
        _TTS_MODEL = KittenTTS(model_name)
    model = _TTS_MODEL

    available = list(getattr(model, "available_voices", []) or [])
    selected_voice = os.environ.get("KITTENTTS_VOICE", voice).strip() or voice
    if available and selected_voice not in available:
        selected_voice = "Jasper" if "Jasper" in available else available[0]

    segments: list[np.ndarray] = []
    for chunk in split_tts_text(text):
        audio = np.asarray(
            model.generate(chunk, voice=selected_voice), dtype=np.float32
        ).reshape(-1)
        if audio.size:
            segments.append(audio)
            segments.append(np.zeros(int(0.18 * 24000), dtype=np.float32))
    combined = np.concatenate(segments) if segments else np.zeros(2400, dtype=np.float32)
    sf.write(output, combined, 24000)
    return output


def make_backend_tables(answer_results: list[dict[str, Any]], output_dir: str | Path) -> dict[str, str]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    short_columns = ["question", "voice record", "transcript", "feedback", "proofread version"]
    long_columns = short_columns + ["grammar", "fluency & coherence", "lexical resource (vocabulary)", "pronunciation"]
    short_rows: list[dict[str, str]] = []
    long_rows: list[dict[str, str]] = []
    for item in sorted(answer_results, key=lambda value: int(value.get("answer_index", 0))):
        feedback = item.get("feedback") or {}
        short = {
            "question": str(item.get("question") or ""),
            "voice record": f"answers/{int(item.get('answer_index', 0)):03d}/answer_{int(item.get('answer_index', 0))}.wav",
            "transcript": str(item.get("transcript") or ""),
            "feedback": str(feedback.get("short_feedback") or ""),
            "proofread version": str(feedback.get("proofread_version") or ""),
        }
        long_rows.append(
            {
                **short,
                "grammar": str(feedback.get("grammar") or ""),
                "fluency & coherence": str(feedback.get("fluency_coherence") or ""),
                "lexical resource (vocabulary)": str(feedback.get("lexical_resource") or ""),
                "pronunciation": str(feedback.get("pronunciation") or ""),
            }
        )
        short_rows.append(short)

    paths = {
        "short_csv": output / "feedback_2_table.csv",
        "long_csv": output / "feedback_2_table_long.csv",
    }
    for path, rows, columns in (
        (paths["short_csv"], short_rows, short_columns),
        (paths["long_csv"], long_rows, long_columns),
    ):
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
    return {key: str(value) for key, value in paths.items()}


def zip_directory(source: str | Path, destination: str | Path) -> Path:
    source_path = Path(source)
    destination_path = Path(destination)
    destination_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination_path, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in source_path.rglob("*"):
            if path.is_file() and path.resolve() != destination_path.resolve():
                archive.write(path, path.relative_to(source_path))
    return destination_path
