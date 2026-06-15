from __future__ import annotations

import argparse
import csv
import html
import re
from pathlib import Path
from typing import Any, Iterable


TABLE_HEADERS = [
    "question",
    "voice record",
    "transcript",
    "feedback",
    "proofread version",
]

DISPLAY_HEADERS = [
    "Question",
    "Voice record",
    "Transcript",
    "Feedback",
    "Proofread version",
]


def _as_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _entry_sort_key(entry: dict[str, Any]) -> tuple[int, str]:
    raw_index = entry.get("index", 0)
    try:
        return int(raw_index), _as_text(entry.get("question"))
    except (TypeError, ValueError):
        return 0, _as_text(entry.get("question"))


def sorted_answer_entries(entries: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(list(entries), key=_entry_sort_key)


def answer_rows(entries: Iterable[dict[str, Any]]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for entry in sorted_answer_entries(entries):
        rows.append(
            {
                "question": _as_text(entry.get("question")),
                "voice record": _as_text(entry.get("wav_path") or entry.get("audio")),
                "transcript": _as_text(entry.get("transcript")),
                "feedback": _as_text(entry.get("feedback_raw") or entry.get("feedback")),
                "proofread version": _as_text(
                    entry.get("proofread_text") or entry.get("proofread_version")
                ),
            }
        )
    return rows


def _markdown_cell(value: str) -> str:
    value = _as_text(value)
    value = value.replace("|", "\\|")
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    return "<br>".join(line.strip() for line in value.split("\n") if line.strip())


def build_markdown_table(entries: Iterable[dict[str, Any]]) -> str:
    rows = answer_rows(entries)
    lines = [
        "| " + " | ".join(DISPLAY_HEADERS) + " |",
        "| " + " | ".join("---" for _ in DISPLAY_HEADERS) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(_markdown_cell(row[key]) for key in TABLE_HEADERS) + " |")
    return "\n".join(lines)


def write_feedback_csv(entries: Iterable[dict[str, Any]], output_path: str | Path) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = answer_rows(entries)
    with path.open("w", encoding="utf-8-sig", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=TABLE_HEADERS)
        writer.writeheader()
        writer.writerows(rows)
    return path


def _audio_html(value: str) -> str:
    if not value:
        return ""

    path = Path(value)
    escaped_value = html.escape(value)
    if not path.exists():
        return escaped_value

    try:
        uri = path.resolve().as_uri()
    except ValueError:
        return escaped_value

    name = html.escape(path.name)
    escaped_uri = html.escape(uri, quote=True)
    return (
        f'<audio controls preload="none" src="{escaped_uri}"></audio>'
        f'<div class="audio-path">{name}</div>'
        f'<div class="file-path">{escaped_value}</div>'
    )


def _html_cell(value: str) -> str:
    escaped = html.escape(_as_text(value))
    return escaped.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br>")


def write_feedback_html(
    entries: Iterable[dict[str, Any]],
    output_path: str | Path,
    *,
    title: str = "IELTS Speaking Feedback Table",
) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = answer_rows(entries)

    header_html = "".join(f"<th>{html.escape(label)}</th>" for label in DISPLAY_HEADERS)
    row_html = []
    for row in rows:
        row_html.append(
            "<tr>"
            f"<td>{_html_cell(row['question'])}</td>"
            f"<td>{_audio_html(row['voice record'])}</td>"
            f"<td>{_html_cell(row['transcript'])}</td>"
            f"<td>{_html_cell(row['feedback'])}</td>"
            f"<td>{_html_cell(row['proofread version'])}</td>"
            "</tr>"
        )

    document = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <style>
    :root {{
      color-scheme: light;
      font-family: Arial, Helvetica, sans-serif;
      background: #f6f7f9;
      color: #172033;
    }}
    body {{
      margin: 0;
      padding: 24px;
    }}
    h1 {{
      margin: 0 0 18px;
      font-size: 24px;
      font-weight: 700;
    }}
    .table-wrap {{
      overflow-x: auto;
      background: #ffffff;
      border: 1px solid #d8dee8;
    }}
    table {{
      width: 100%;
      min-width: 1200px;
      border-collapse: collapse;
      table-layout: fixed;
    }}
    th, td {{
      border: 1px solid #d8dee8;
      padding: 12px;
      vertical-align: top;
      text-align: left;
      line-height: 1.45;
      font-size: 14px;
    }}
    th {{
      position: sticky;
      top: 0;
      z-index: 1;
      background: #edf2f7;
      font-size: 13px;
      text-transform: uppercase;
      letter-spacing: 0;
    }}
    th:nth-child(1), td:nth-child(1) {{ width: 16%; }}
    th:nth-child(2), td:nth-child(2) {{ width: 14%; }}
    th:nth-child(3), td:nth-child(3) {{ width: 22%; }}
    th:nth-child(4), td:nth-child(4) {{ width: 30%; }}
    th:nth-child(5), td:nth-child(5) {{ width: 18%; }}
    audio {{
      width: 100%;
      max-width: 220px;
    }}
    .audio-path {{
      margin-top: 8px;
      font-weight: 700;
    }}
    .file-path {{
      margin-top: 4px;
      overflow-wrap: anywhere;
      color: #526071;
      font-size: 12px;
    }}
  </style>
</head>
<body>
  <h1>{html.escape(title)}</h1>
  <div class="table-wrap">
    <table>
      <thead><tr>{header_html}</tr></thead>
      <tbody>
        {''.join(row_html)}
      </tbody>
    </table>
  </div>
</body>
</html>
"""
    path.write_text(document, encoding="utf-8")
    return path


def _write_detailed_blocks(fp: Any, entries: list[dict[str, Any]]) -> None:
    for entry in entries:
        fp.write("-" * 40 + "\n")
        fp.write(f"ANSWER {entry.get('index', '')} - {entry.get('part', '')}\n")
        fp.write(f"Question: {_as_text(entry.get('question'))}\n")
        fp.write(f"Audio: {_as_text(entry.get('wav_path') or entry.get('audio'))}\n")
        fp.write(f"Transcript: {_as_text(entry.get('transcript'))}\n")

        proofread = _as_text(entry.get("proofread_text") or entry.get("proofread_version"))
        if proofread:
            fp.write(f"Proofread version: {proofread}\n")

        if entry.get("transcription_seconds") is not None:
            fp.write(
                "ElevenLabs transcription time: "
                f"{entry['transcription_seconds']:.2f} seconds\n"
            )

        pron = entry.get("pronunciation_report") or {}
        if pron:
            fp.write("Pronunciation report:\n")
            fp.write(f"  Status: {'OK' if pron.get('ok') else 'FAILED/SKIPPED'}\n")
            if pron.get("response_seconds") is not None:
                fp.write(f"  Colab response time: {pron.get('response_seconds')} seconds\n")
            if pron.get("zip_path"):
                fp.write(f"  ZIP: {pron.get('zip_path')}\n")
            if pron.get("extract_dir"):
                fp.write(f"  Extracted folder: {pron.get('extract_dir')}\n")
            if pron.get("error"):
                fp.write(f"  Error: {pron.get('error')}\n")

        fp.write("Feedback:\n")
        fp.write(_as_text(entry.get("feedback_raw") or entry.get("feedback")) + "\n\n")


def save_feedback_reports(
    answers_folder: str | Path,
    entries: Iterable[dict[str, Any]],
    final_report: str,
) -> dict[str, Path]:
    folder = Path(answers_folder)
    folder.mkdir(parents=True, exist_ok=True)
    ordered_entries = sorted_answer_entries(entries)

    feedback_path = folder / "feedback.txt"
    csv_path = folder / "feedback_table.csv"
    html_path = folder / "feedback_table.html"

    write_feedback_csv(ordered_entries, csv_path)
    write_feedback_html(ordered_entries, html_path)

    with feedback_path.open("w", encoding="utf-8") as fp:
        fp.write("SPEAKING ANSWER TABLE\n")
        fp.write(build_markdown_table(ordered_entries))
        fp.write("\n\nDETAILED FEEDBACK\n")
        _write_detailed_blocks(fp, ordered_entries)
        fp.write("-" * 40 + "\n")
        fp.write("FINAL OVERALL REPORT\n")
        fp.write(_as_text(final_report) + "\n")
        fp.write("-" * 40 + "\n")

    return {
        "feedback_txt": feedback_path,
        "feedback_csv": csv_path,
        "feedback_html": html_path,
    }


_ANSWER_HEADER_RE = re.compile(r"^ANSWER\s+(\d+)\s+-\s+(Part\s+\d+)\s*$", re.MULTILINE)


def parse_feedback_text(text: str) -> tuple[list[dict[str, str]], str]:
    matches = list(_ANSWER_HEADER_RE.finditer(text))
    entries: list[dict[str, str]] = []
    final_report = ""

    final_match = re.search(r"^FINAL OVERALL REPORT\s*$", text, flags=re.MULTILINE)
    final_start = final_match.start() if final_match else len(text)

    for pos, match in enumerate(matches):
        start = match.start()
        next_start = matches[pos + 1].start() if pos + 1 < len(matches) else final_start
        block = text[start:next_start].strip()

        def field(name: str) -> str:
            field_match = re.search(rf"^{re.escape(name)}:\s*(.*)$", block, re.MULTILINE)
            return field_match.group(1).strip() if field_match else ""

        feedback = ""
        feedback_match = re.search(r"^Feedback:\s*$", block, flags=re.MULTILINE)
        if feedback_match:
            feedback = block[feedback_match.end() :].strip()

        proofread_match = re.search(
            r"^Proofread(?: version)?:\s*(.*)$",
            block,
            flags=re.IGNORECASE | re.MULTILINE,
        )

        entries.append(
            {
                "index": match.group(1),
                "part": match.group(2),
                "question": field("Question"),
                "wav_path": field("Audio"),
                "transcript": field("Transcript"),
                "feedback_raw": feedback,
                "proofread_text": proofread_match.group(1).strip() if proofread_match else "",
            }
        )

    if final_match:
        final_report = text[final_match.end() :].strip("- \n\r\t")

    return entries, final_report


def _safe_output_stem(source_path: Path) -> str:
    stem = re.sub(r"[^A-Za-z0-9_-]+", "_", source_path.stem).strip("_").lower()
    return f"{stem or 'feedback'}_table"


def export_feedback_text_file(
    source_path: str | Path,
    output_dir: str | Path,
    *,
    missing_proofread_text: str = "",
) -> dict[str, Path]:
    source = Path(source_path)
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)

    entries, _final_report = parse_feedback_text(
        source.read_text(encoding="utf-8", errors="replace")
    )
    if not entries:
        raise ValueError(f"No ANSWER blocks found in {source}")

    if missing_proofread_text:
        for entry in entries:
            if not entry.get("proofread_text"):
                entry["proofread_text"] = missing_proofread_text

    output_stem = _safe_output_stem(source)
    csv_path = write_feedback_csv(entries, destination / f"{output_stem}.csv")
    html_path = write_feedback_html(
        entries,
        destination / f"{output_stem}.html",
        title=f"IELTS Speaking Feedback Table - {source.name}",
    )
    markdown_path = destination / f"{output_stem}.md"
    markdown_path.write_text(build_markdown_table(entries), encoding="utf-8")

    return {
        "feedback_csv": csv_path,
        "feedback_html": html_path,
        "feedback_markdown": markdown_path,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert an IELTS speaking feedback.txt file into table outputs."
    )
    parser.add_argument("feedback_txt", help="Path to the feedback .txt file to parse.")
    parser.add_argument(
        "--output-dir",
        default="answers",
        help="Folder where the CSV, HTML, and Markdown table files will be written.",
    )
    parser.add_argument(
        "--missing-proofread-text",
        default="",
        help="Optional text to put in proofread cells when the source file has none.",
    )
    args = parser.parse_args()

    try:
        reports = export_feedback_text_file(
            args.feedback_txt,
            args.output_dir,
            missing_proofread_text=args.missing_proofread_text,
        )
    except Exception as exc:
        parser.exit(1, f"Error: {exc}\n")

    for path in reports.values():
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
