from __future__ import annotations

import json
import math
import re
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Mapping

from docx import Document


SPEAKING_WORD_FILENAME = "IELTS_Speaking_Feedback.docx"
SPEAKING_RESULT_FILENAME = "speaking_result.json"
SPEAKING_AUDIO_FILENAME = "final_feedback.wav"
SPEAKING_BUNDLE_FILENAME = "ielts_speaking_complete_report.zip"

WRITING_TASK1_WORD_FILENAME = "latest_task1_detailed_report.docx"
WRITING_TASK1_JSON_FILENAME = "latest_task1_detailed_report.json"
WRITING_TASK2_WORD_FILENAME = "latest_task2_detailed_report.docx"
WRITING_TASK2_JSON_FILENAME = "latest_task2_detailed_report.json"

_SPEAKING_RUN_RE = re.compile(
    r"^speaking_test_(?P<test_number>[1-4])_(?P<timestamp>\d{8}_\d{6})$"
)
_NUMBER_RE = re.compile(r"(?<!\d)(?P<value>\d(?:\.\d+)?)(?!\d)")
_TASK2_FINAL_BAND_RE = re.compile(
    r"\bFinal\s+Band\s+Score\s*[:\-\u2013\u2014]\s*"
    r"(?P<value>\d(?:\.\d+)?)\b",
    flags=re.IGNORECASE,
)

_SPEAKING_CRITERIA = (
    "fluency_coherence",
    "lexical_resource",
    "grammar",
    "pronunciation",
)


def _normalise_label(value: Any) -> str:
    text = str(value or "").strip().lower().replace("&", " and ")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text).split())


def _decimal_value(value: Any, *, label: str) -> Decimal:
    if isinstance(value, bool):
        raise TypeError(f"{label} must be numeric, not bool.")
    try:
        number = Decimal(str(value).strip())
    except (InvalidOperation, AttributeError, ValueError) as exc:
        raise ValueError(f"{label} must be a finite number: {value!r}") from exc
    if not number.is_finite():
        raise ValueError(f"{label} must be a finite number: {value!r}")
    return number


def round_to_half(value: Any) -> float:
    """Round a numeric value to the nearest 0.5 using half-up ties."""

    number = _decimal_value(value, label="value")
    rounded = (number * 2).quantize(Decimal("1"), rounding=ROUND_HALF_UP) / 2
    return float(rounded)


def round_to_whole(value: Any) -> int:
    """Round an individual Writing task band to a whole number."""

    number = _decimal_value(value, label="value")
    return int(number.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def weighted_writing_band(task1_band: Any, task2_band: Any) -> float:
    """Return the IELTS Writing band with Task 2 weighted twice Task 1."""

    task1 = _decimal_value(task1_band, label="Task 1 band")
    task2 = _decimal_value(task2_band, label="Task 2 band")
    return round_to_half((task1 + (task2 * 2)) / 3)


def _parse_band(value: Any, *, label: str) -> float:
    match = _NUMBER_RE.search(str(value or ""))
    if match is None:
        raise ValueError(f"Could not find {label} in {value!r}.")
    band = float(match.group("value"))
    if not math.isfinite(band) or not 0 <= band <= 9:
        raise ValueError(f"{label} must be between 0 and 9; got {band!r}.")
    return band


def _speaking_score_key(header: str) -> str | None:
    label = _normalise_label(header)
    if label == "overall":
        return "overall_band"
    if "fluency" in label and "coherence" in label:
        return "fluency_coherence"
    if "lexical" in label or "vocabulary" in label:
        return "lexical_resource"
    if "grammar" in label or "grammatical" in label:
        return "grammar"
    if "pronunciation" in label:
        return "pronunciation"
    return None


def _speaking_score_values(document: Any) -> dict[str, float]:
    for table in document.tables:
        if len(table.rows) < 2:
            continue
        for row_index in range(len(table.rows) - 1):
            headers = [cell.text for cell in table.rows[row_index].cells]
            keys = [_speaking_score_key(header) for header in headers]
            if "overall_band" not in keys or sum(key is not None for key in keys) < 5:
                continue
            values = [cell.text for cell in table.rows[row_index + 1].cells]
            parsed: dict[str, float] = {}
            for key, value in zip(keys, values):
                if key is not None:
                    parsed[key] = _parse_band(value, label=key.replace("_", " "))
            if "overall_band" in parsed and all(
                criterion in parsed for criterion in _SPEAKING_CRITERIA
            ):
                return parsed
    raise ValueError("The Speaking Word report does not contain the expected score table.")


def _speaking_summary(document: Any) -> str:
    paragraphs = [str(paragraph.text or "").strip() for paragraph in document.paragraphs]
    start: int | None = None
    for index, text in enumerate(paragraphs):
        if _normalise_label(text) == "overall summary":
            start = index + 1
            break

    stop_labels = {
        "strengths",
        "main problems",
        "how to improve",
        "criterion detail",
        "per answer feedback",
    }
    if start is not None:
        summary_parts: list[str] = []
        for text in paragraphs[start:]:
            if _normalise_label(text) in stop_labels:
                break
            if text:
                summary_parts.append(text)
        summary = "\n\n".join(summary_parts).strip()
        if summary:
            return summary

    for text in paragraphs:
        if "IELTS SPEAKING ASSESSMENT" in text.upper():
            return text
    raise ValueError("The Speaking Word report does not contain an Overall Summary.")


def load_speaking_word_result(word_path: Path) -> dict[str, Any]:
    """Read authoritative bands and summary from a Speaking Word report."""

    path = Path(word_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(path)

    document = Document(str(path))
    scores = _speaking_score_values(document)
    summary = _speaking_summary(document)
    test_number: int | None = None
    for paragraph in document.paragraphs:
        match = re.search(
            r"\bCambridge\s+Speaking\s+Test\s+([1-4])\b",
            paragraph.text or "",
            flags=re.IGNORECASE,
        )
        if match:
            test_number = int(match.group(1))
            break

    overall_band = scores["overall_band"]
    result: dict[str, Any] = {
        "band": overall_band,
        "overall_band": overall_band,
        "bands": {
            key: {"band": scores[key]} for key in _SPEAKING_CRITERIA
        },
        "summary": summary,
        "overall_long_report": summary,
        "word_report_path": str(path),
    }
    if test_number is not None:
        result["test_number"] = test_number
    return result


def _read_json_mapping(path: Path) -> dict[str, Any] | None:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None
    return value if isinstance(value, dict) else None


def _speaking_artifacts_for_run(run_dir: Path) -> dict[str, Path] | None:
    artifacts = {
        "output_folder": run_dir.resolve(),
        "word_report": (run_dir / SPEAKING_WORD_FILENAME).resolve(),
        "result_json": (run_dir / SPEAKING_RESULT_FILENAME).resolve(),
        "final_audio": (run_dir / SPEAKING_AUDIO_FILENAME).resolve(),
        "server_bundle": (run_dir / SPEAKING_BUNDLE_FILENAME).resolve(),
    }
    files = [path for key, path in artifacts.items() if key != "output_folder"]
    try:
        if not all(path.is_file() and path.stat().st_size > 0 for path in files):
            return None
    except OSError:
        return None

    payload = _read_json_mapping(artifacts["result_json"])
    if payload is None or payload.get("ok") is False:
        return None
    return artifacts


def discover_speaking_artifacts(
    test_root: Path, test_number: int
) -> dict[str, Path] | None:
    """Find the newest complete timestamped Speaking run for one test.

    ``test_root`` may be either the answers root or its ``testN`` child. A run
    is complete only when its canonical Word, JSON, WAV, and ZIP files exist and
    the JSON contains an object. The timestamp in the directory name is the
    ordering authority; filesystem modification times may change after copying.
    """

    number = int(test_number)
    if number not in (1, 2, 3, 4):
        raise ValueError("test_number must be 1, 2, 3, or 4.")

    root = Path(test_root).expanduser().resolve()
    search_roots = [root]
    nested = root / f"test{number}"
    if root.name.lower() != f"test{number}" and nested.is_dir():
        search_roots.append(nested)

    candidates: list[tuple[str, Path]] = []
    for search_root in search_roots:
        if not search_root.is_dir():
            continue
        direct_match = _SPEAKING_RUN_RE.fullmatch(search_root.name)
        if direct_match and int(direct_match.group("test_number")) == number:
            candidates.append((direct_match.group("timestamp"), search_root))
        try:
            children = list(search_root.iterdir())
        except OSError:
            continue
        for child in children:
            if not child.is_dir():
                continue
            match = _SPEAKING_RUN_RE.fullmatch(child.name)
            if match is None or int(match.group("test_number")) != number:
                continue
            candidates.append((match.group("timestamp"), child))

    for _timestamp, run_dir in sorted(candidates, key=lambda item: item[0], reverse=True):
        artifacts = _speaking_artifacts_for_run(run_dir)
        if artifacts is not None:
            return artifacts
    return None


def _merge_speaking_word_values(
    json_result: Mapping[str, Any], word_result: Mapping[str, Any]
) -> dict[str, Any]:
    merged = dict(json_result)
    existing_bands = json_result.get("bands")
    source_bands = existing_bands if isinstance(existing_bands, Mapping) else {}
    word_bands = word_result.get("bands")
    authoritative_bands = word_bands if isinstance(word_bands, Mapping) else {}

    bands: dict[str, dict[str, Any]] = {}
    for key in _SPEAKING_CRITERIA:
        existing = source_bands.get(key)
        criterion = dict(existing) if isinstance(existing, Mapping) else {}
        word_criterion = authoritative_bands.get(key)
        if isinstance(word_criterion, Mapping) and "band" in word_criterion:
            criterion["band"] = word_criterion["band"]
        bands[key] = criterion

    merged.update(word_result)
    merged["bands"] = bands
    return merged


def load_speaking_result(
    test_root: Path, test_number: int
) -> tuple[dict[str, Any], dict[str, Path]] | None:
    """Load JSON detail and overwrite display values from the local Word file."""

    artifacts = discover_speaking_artifacts(test_root, test_number)
    if artifacts is None:
        return None

    json_result = _read_json_mapping(artifacts["result_json"]) or {}
    word_result = load_speaking_word_result(artifacts["word_report"])
    result = _merge_speaking_word_values(json_result, word_result)
    result.update(
        {
            "word_report_path": str(artifacts["word_report"]),
            "result_json_path": str(artifacts["result_json"]),
            "final_audio_path": str(artifacts["final_audio"]),
            "local_bundle_path": str(artifacts["server_bundle"]),
            "output_folder": str(artifacts["output_folder"]),
        }
    )
    return result, artifacts


def load_writing_task1_word_result(word_path: Path) -> dict[str, Any]:
    """Read the authoritative Final Band row from the Task 1 score table."""

    path = Path(word_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    document = Document(str(path))
    for table in document.tables:
        for row in table.rows:
            if len(row.cells) < 2:
                continue
            label = _normalise_label(row.cells[0].text)
            if label not in {"final band", "final band score"}:
                continue
            band = _parse_band(row.cells[1].text, label="Task 1 Final Band")
            return {
                "band": band,
                "final_band_score": band,
                "report_docx_path": str(path),
            }
    raise ValueError("The Task 1 Word report does not contain a Final Band table row.")


def load_writing_task2_word_result(word_path: Path) -> dict[str, Any]:
    """Read Final Band Score text from a Task 2 Word report."""

    path = Path(word_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    document = Document(str(path))
    text_parts = [paragraph.text for paragraph in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            text_parts.extend(cell.text for cell in row.cells)
    matches = list(_TASK2_FINAL_BAND_RE.finditer("\n".join(text_parts)))
    if not matches:
        raise ValueError("The Task 2 Word report does not contain Final Band Score text.")
    band = _parse_band(matches[-1].group("value"), label="Task 2 Final Band Score")
    return {
        "band": band,
        "final_band_score": band,
        "report_docx_path": str(path),
    }


def _writing_output_dir(writing_dir: Path) -> Path:
    root = Path(writing_dir).expanduser().resolve()
    direct_names = (WRITING_TASK1_WORD_FILENAME, WRITING_TASK2_WORD_FILENAME)
    if any((root / name).is_file() for name in direct_names):
        return root
    nested = root / "writing_outputs"
    return nested if nested.is_dir() else root


def _merge_writing_detail(
    json_path: Path, word_result: Mapping[str, Any]
) -> dict[str, Any]:
    detail = _read_json_mapping(json_path) or {}
    merged = dict(detail)
    merged.update(word_result)
    if json_path.is_file():
        merged["report_json_path"] = str(json_path.resolve())
    return merged


def load_writing_result(writing_dir: Path) -> dict[str, Any]:
    """Load Task 1/2 reports and calculate the 1:2 weighted Writing band.

    JSON is retained for detailed feedback, while each task's final band is
    always overwritten with the value parsed from its Word report.
    """

    output_dir = _writing_output_dir(writing_dir)
    task1_word = output_dir / WRITING_TASK1_WORD_FILENAME
    task1_json = output_dir / WRITING_TASK1_JSON_FILENAME
    task2_word = output_dir / WRITING_TASK2_WORD_FILENAME
    task2_json = output_dir / WRITING_TASK2_JSON_FILENAME

    reports: dict[str, Path] = {}
    result: dict[str, Any] = {"reports": reports}
    task1_band: float | None = None
    task2_band: float | None = None

    if task1_word.is_file():
        word_result = load_writing_task1_word_result(task1_word)
        task1 = _merge_writing_detail(task1_json, word_result)
        task1_band = float(word_result["band"])
        result["task1"] = task1
        result["task1_band"] = round_to_whole(task1_band)
        reports["task1_word"] = task1_word.resolve()
        if task1_json.is_file():
            reports["task1_json"] = task1_json.resolve()

    if task2_word.is_file():
        word_result = load_writing_task2_word_result(task2_word)
        task2 = _merge_writing_detail(task2_json, word_result)
        task2_band = float(word_result["band"])
        result["task2"] = task2
        result["task2_band"] = round_to_whole(task2_band)
        reports["task2_word"] = task2_word.resolve()
        if task2_json.is_file():
            reports["task2_json"] = task2_json.resolve()

    if task1_band is None and task2_band is None:
        return {}

    if task1_band is not None and task2_band is not None:
        raw = (
            _decimal_value(task1_band, label="Task 1 band")
            + 2 * _decimal_value(task2_band, label="Task 2 band")
        ) / 3
        band = round_to_half(raw)
        result["weighted_score"] = float(raw)
        result["band"] = band
        result["overall_band"] = band
    else:
        result["band"] = None
        result["overall_band"] = None

    return result


__all__ = [
    "discover_speaking_artifacts",
    "load_speaking_result",
    "load_speaking_word_result",
    "load_writing_result",
    "load_writing_task1_word_result",
    "load_writing_task2_word_result",
    "round_to_half",
    "round_to_whole",
    "weighted_writing_band",
]
