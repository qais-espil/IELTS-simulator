from __future__ import annotations

import csv
import html
import json
from pathlib import Path
from typing import Any, Iterable

SHORT_COLUMNS = [
    "question",
    "voice record",
    "transcript",
    "feedback",
    "proofread version",
]

LONG_COLUMNS = SHORT_COLUMNS + [
    "grammar",
    "fluency & coherence",
    "lexical resource (vocabulary)",
    "pronunciation",
]


def _text(value: Any, fallback: str = "") -> str:
    if value is None:
        return fallback
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False, indent=2)
    return str(value).strip()


def build_feedback_rows(
    answers: Iterable[dict[str, Any]],
    answers_folder: str | Path,
) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """Build the user's requested short and long table shapes.

    ``voice record`` is always rewritten to the local WAV path so the reports
    remain useful on the student's computer even though the server also keeps
    a temporary copy while processing.
    """

    folder = Path(answers_folder).expanduser().resolve()
    short_rows: list[dict[str, str]] = []
    long_rows: list[dict[str, str]] = []

    for answer in sorted(answers, key=lambda item: int(item.get("answer_index", 0))):
        index = int(answer.get("answer_index", 0))
        local_path = Path(answer.get("local_wav_path") or folder / f"answer_{index}.wav")
        feedback = answer.get("feedback") or {}

        short = {
            "question": _text(answer.get("question")),
            "voice record": str(local_path),
            "transcript": _text(answer.get("transcript"), "[Transcript unavailable]"),
            "feedback": _text(
                feedback.get("short_feedback") or answer.get("short_feedback"),
                "[Feedback unavailable]",
            ),
            "proofread version": _text(
                feedback.get("proofread_version") or answer.get("proofread_version"),
                "[Proofread version unavailable]",
            ),
        }
        long = {
            **short,
            "grammar": _text(feedback.get("grammar"), "[Not available]"),
            "fluency & coherence": _text(
                feedback.get("fluency_coherence"), "[Not available]"
            ),
            "lexical resource (vocabulary)": _text(
                feedback.get("lexical_resource"), "[Not available]"
            ),
            "pronunciation": _text(
                feedback.get("pronunciation"), "[Not available]"
            ),
        }
        short_rows.append(short)
        long_rows.append(long)

    return short_rows, long_rows


def _write_csv(path: Path, rows: list[dict[str, str]], columns: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _write_html(path: Path, rows: list[dict[str, str]], columns: list[str], title: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    parts = [
        "<!doctype html>",
        "<html><head><meta charset='utf-8'>",
        f"<title>{html.escape(title)}</title>",
        "<style>",
        "body{font-family:Segoe UI,Arial,sans-serif;background:#0b1020;color:#eef4ff;margin:24px}",
        "h1{font-size:24px}table{border-collapse:collapse;width:100%;background:#111936}",
        "th,td{border:1px solid #2b3a68;padding:10px;vertical-align:top;text-align:left;white-space:pre-wrap}",
        "th{background:#172450;color:#8ef1e6;position:sticky;top:0}",
        "tr:nth-child(even){background:#0e1730}a{color:#8fb1ff}",
        "</style></head><body>",
        f"<h1>{html.escape(title)}</h1>",
        "<table><thead><tr>",
    ]
    parts.extend(f"<th>{html.escape(col)}</th>" for col in columns)
    parts.append("</tr></thead><tbody>")
    for row in rows:
        parts.append("<tr>")
        for col in columns:
            value = row.get(col, "")
            if col == "voice record" and value:
                uri = Path(value).resolve().as_uri()
                cell = f"<a href='{html.escape(uri, quote=True)}'>{html.escape(value)}</a>"
            else:
                cell = html.escape(value).replace("\n", "<br>")
            parts.append(f"<td>{cell}</td>")
        parts.append("</tr>")
    parts.append("</tbody></table></body></html>")
    path.write_text("".join(parts), encoding="utf-8")


def save_feedback_reports(
    answers_folder: str | Path,
    answers_log: Iterable[dict[str, Any]],
    final_report: str | dict[str, Any] = "",
) -> dict[str, str]:
    """Save short/long CSVs, HTML tables, the JSON result, and a text report."""

    folder = Path(answers_folder).expanduser().resolve()
    folder.mkdir(parents=True, exist_ok=True)
    answers = list(answers_log)
    short_rows, long_rows = build_feedback_rows(answers, folder)

    short_csv = folder / "feedback_2_table.csv"
    long_csv = folder / "feedback_2_table_long.csv"
    short_html = folder / "feedback_2_table.html"
    long_html = folder / "feedback_2_table_long.html"
    feedback_txt = folder / "feedback.txt"
    table_data_json = folder / "feedback_tables_data.json"

    _write_csv(short_csv, short_rows, SHORT_COLUMNS)
    _write_csv(long_csv, long_rows, LONG_COLUMNS)
    _write_html(
        short_html,
        short_rows,
        SHORT_COLUMNS,
        "IELTS Speaking Assessment Summary",
    )
    _write_html(
        long_html,
        long_rows,
        LONG_COLUMNS,
        "IELTS Speaking Detailed Assessment",
    )

    text_parts: list[str] = []
    for answer in sorted(answers, key=lambda item: int(item.get("answer_index", 0))):
        feedback = answer.get("feedback") or {}
        text_parts.extend(
            [
                "=" * 78,
                f"ANSWER {int(answer.get('answer_index', 0)) + 1} — {answer.get('part', '')}",
                f"Question: {_text(answer.get('question'))}",
                "",
                "Transcript:",
                _text(answer.get("transcript"), "[Transcript unavailable]"),
                "",
                "Short feedback:",
                _text(feedback.get("short_feedback"), "[Feedback unavailable]"),
                "",
                "Proofread version:",
                _text(feedback.get("proofread_version"), "[Unavailable]"),
                "",
            ]
        )
    text_parts.extend(["=" * 78, "FINAL OVERALL REPORT", _text(final_report)])
    feedback_txt.write_text("\n".join(text_parts).strip() + "\n", encoding="utf-8")

    result_payload = {
        "answers": answers,
        "final_report": final_report,
        "short_columns": SHORT_COLUMNS,
        "long_columns": LONG_COLUMNS,
    }
    table_data_json.write_text(json.dumps(result_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "feedback_txt": str(feedback_txt),
        "feedback_csv": str(short_csv),
        "feedback_html": str(short_html),
        "feedback_long_csv": str(long_csv),
        "feedback_long_html": str(long_html),
        "table_data_json": str(table_data_json),
    }
