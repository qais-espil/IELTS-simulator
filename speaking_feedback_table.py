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

LONG_TABLE_HEADERS = [
    "grammar",
    "fluency & coherence",
    "lexical resource (vocabulary)",
    "pronunciation",
]

LONG_DISPLAY_HEADERS = [
    "Grammar",
    "Fluency & Coherence",
    "Lexical Resource (Vocabulary)",
    "Pronunciation",
]

IELTS_SCORE_DISPLAY_KEYS = tuple(LONG_DISPLAY_HEADERS)

_LABEL_ALIASES: dict[str, tuple[str, ...]] = {
    "overall": (
        r"overall(?:\s+(?:assessment|feedback|comment|comments|score|band|evaluation))?",
        r"final\s+(?:assessment|feedback|comment|comments|verdict)",
        r"summary\s+(?:assessment|feedback|comment|comments)",
    ),
    "grammar": (
        r"grammar",
        r"grammatical\s+range\s*(?:&|and)\s*accuracy",
        r"grammatical\s+accuracy",
        r"gra",
    ),
    "fluency & coherence": (
        r"fluency\s*(?:&|and)\s*coherence",
        r"fluency\s*/\s*coherence",
        r"fluency",
        r"coherence",
        r"fc",
    ),
    "lexical resource (vocabulary)": (
        r"lexical\s+resource(?:\s*\(\s*vocabulary\s*\))?",
        r"vocabulary",
        r"word\s+choice",
        r"lexis",
        r"lr",
    ),
    "pronunciation": (
        r"pronunciation(?:\s+report)?",
        r"pronunciation\s*(?:&|and)\s*intonation",
        r"intonation",
        r"pron",
    ),
    # Extra labels used only as boundaries when slicing a section.
    "brevity": (r"brevity",),
    "personalization": (r"personalization", r"personalisation"),
    "naturalness": (r"naturalness",),
    "relevance": (r"relevance",),
    "length": (r"length",),
    "organization": (r"organization", r"organisation"),
    "coverage": (r"coverage", r"sub\s*-?\s*question\s+coverage", r"cue\s+point\s+coverage"),
    "content type": (r"content\s+type",),
    "analysis": (r"comparative\s*/?\s*analytical", r"analysis"),
    "strengths": (r"strengths?",),
    "weaknesses": (r"weaknesses?",),
    "suggestions": (r"suggestions(?:\s+for\s+improvement)?", r"actionable\s+suggestions"),
    "comments": (r"comments?", r"evaluation"),
    "criterion": (r"criterion", r"criteria"),
}

_ALIAS_TO_CANONICAL: dict[str, str] = {}
for _canonical_label, _patterns in _LABEL_ALIASES.items():
    for _pattern in _patterns:
        _ALIAS_TO_CANONICAL[_pattern] = _canonical_label

_ALL_LABEL_PATTERNS = sorted(
    (pattern for patterns in _LABEL_ALIASES.values() for pattern in patterns),
    key=len,
    reverse=True,
)
_LABEL_RE = re.compile(
    r"(?<![A-Za-z])(?P<label>" + "|".join(_ALL_LABEL_PATTERNS) + r")\s*(?:[:\-\u2013\u2014])\s*",
    flags=re.IGNORECASE,
)


def _as_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def normalize_table_mode(table_mode: str | None) -> str:
    mode = (table_mode or "short").strip().lower().replace("_", "-")
    if mode in {"short", "summary", "overall"}:
        return "short"
    if mode in {"long", "detailed", "details"}:
        return "long"
    raise ValueError("table_mode must be 'short' or 'long'")


def table_headers(table_mode: str | None = "short") -> list[str]:
    mode = normalize_table_mode(table_mode)
    return TABLE_HEADERS + (LONG_TABLE_HEADERS if mode == "long" else [])


def display_headers(table_mode: str | None = "short") -> list[str]:
    mode = normalize_table_mode(table_mode)
    return DISPLAY_HEADERS + (LONG_DISPLAY_HEADERS if mode == "long" else [])


def _entry_sort_key(entry: dict[str, Any]) -> tuple[int, str]:
    raw_index = entry.get("index", 0)
    try:
        return int(raw_index), _as_text(entry.get("question"))
    except (TypeError, ValueError):
        return 0, _as_text(entry.get("question"))


def sorted_answer_entries(entries: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(list(entries), key=_entry_sort_key)


def _normalise_feedback_for_extraction(feedback_text: str) -> str:
    text = _as_text(feedback_text).replace("\r\n", "\n").replace("\r", "\n")
    # Convert common Markdown label forms into plain "Label:" text.
    text = re.sub(r"\*\*\s*([^*\n]{1,120}?)\s*:\s*\*\*", r"\1:", text)
    text = re.sub(r"__\s*([^_\n]{1,120}?)\s*:\s*__", r"\1:", text)
    text = re.sub(r"\*\*\s*([^*\n]{1,120}?)\s*\*\*\s*:", r"\1:", text)
    text = re.sub(r"__\s*([^_\n]{1,120}?)\s*__\s*:", r"\1:", text)
    text = re.sub(r"\*\*\s*([^*\n]{1,120}?)\s*\*\*", r"\1", text)
    text = re.sub(r"__\s*([^_\n]{1,120}?)\s*__", r"\1", text)
    text = re.sub(r"(?m)^\s{0,3}#{1,6}\s*", "", text)
    text = re.sub(
        r"(?im)^\s*(" + "|".join(_ALL_LABEL_PATTERNS) + r")\s*$",
        lambda match: f"{match.group(1)}:",
        text,
    )
    return text


def _canonical_from_label(label: str) -> str | None:
    label_text = " ".join(_as_text(label).lower().split())
    for canonical, patterns in _LABEL_ALIASES.items():
        for pattern in patterns:
            if re.fullmatch(pattern, label_text, flags=re.IGNORECASE):
                return canonical
    return None


def _label_matches(text: str) -> list[tuple[int, int, str]]:
    matches: list[tuple[int, int, str]] = []
    for match in _LABEL_RE.finditer(text):
        canonical = _canonical_from_label(match.group("label"))
        if canonical is None:
            continue
        matches.append((match.start(), match.end(), canonical))
    matches.sort(key=lambda item: item[0])
    return matches


def _clean_extracted_section(value: str) -> str:
    text = _as_text(value)
    text = re.sub(r"(?:\*\*|__|`)", "", text)
    text = re.sub(r"(?m)^\s*[\-*\u2022]+\s*", "- ", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n[ \t]+", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip(" \t\n\r-")


def _extract_labelled_sections(
    feedback_text: str,
    canonical_names: set[str],
) -> list[dict[str, str | int]]:
    text = _normalise_feedback_for_extraction(feedback_text)
    matches = _label_matches(text)
    sections: list[dict[str, str | int]] = []
    for index, (start, value_start, canonical) in enumerate(matches):
        if canonical not in canonical_names:
            continue
        value_end = matches[index + 1][0] if index + 1 < len(matches) else len(text)
        value = text[value_start:value_end]
        cleaned = _clean_extracted_section(value)
        if cleaned:
            previous_canonical = matches[index - 1][2] if index > 0 else ""
            sections.append(
                {
                    "value": cleaned,
                    "canonical": canonical,
                    "previous_canonical": previous_canonical,
                    "start": start,
                }
            )
    return sections


def _extract_labelled_section(feedback_text: str, canonical_names: set[str]) -> str:
    sections = _extract_labelled_sections(feedback_text, canonical_names)
    return str(sections[0]["value"]) if sections else ""


def _label_alias_matches(label: str, canonical_names: set[str]) -> bool:
    label_text = " ".join(_as_text(label).lower().split())
    for canonical in canonical_names:
        for pattern in _LABEL_ALIASES.get(canonical, ()):  # pragma: no branch
            if re.fullmatch(pattern, label_text, flags=re.IGNORECASE):
                return True
    return False


def _extract_markdown_table_sections(
    feedback_text: str,
    canonical_names: set[str],
) -> list[dict[str, str]]:
    sections: list[dict[str, str]] = []
    previous_canonical = ""
    for raw_line in _normalise_feedback_for_extraction(feedback_text).splitlines():
        line = raw_line.strip()
        if "|" not in line or re.fullmatch(r"\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?", line):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) < 2:
            continue
        canonical = _canonical_from_label(cells[0])
        if canonical is None:
            continue
        value = _clean_extracted_section(" | ".join(cell for cell in cells[1:] if cell))
        if canonical in canonical_names and value:
            sections.append(
                {
                    "value": value,
                    "canonical": canonical,
                    "previous_canonical": previous_canonical,
                }
            )
        previous_canonical = canonical
    return sections


def _extract_markdown_table_row(feedback_text: str, canonical_names: set[str]) -> str:
    sections = _extract_markdown_table_sections(feedback_text, canonical_names)
    return sections[0]["value"] if sections else ""


def _preferred_overall_section(sections: list[dict[str, str | int]]) -> str:
    """Choose the overall block intended for the summary table.

    Some feedback blocks contain multiple Overall labels: an early content-level overall
    and later language-level overalls (Fluency, Lexical, Grammar, etc.) or one after Suggestions.
    The table should use the final/comprehensive one when multiple exist.
    """
    if not sections:
        return ""

    # Prefer an overall after suggestions
    for section in sections:
        if section.get("previous_canonical") == "suggestions":
            return str(section["value"])

    # If there are multiple overalls, prefer the LAST one (most comprehensive)
    # rather than the first one
    if len(sections) >= 2:
        return str(sections[-1]["value"])

    return str(sections[0]["value"])



_DASH_CHARS = "\u2010\u2011\u2012\u2013\u2014\u2015"
_DASH_CLASS = r"\-\u2010\u2011\u2012\u2013\u2014\u2015"

_OVERALL_LABEL_LINE_RE = re.compile(
    r"""
    ^\s*(?:>\s*)?(?:[-*+]\s*)?(?:\d+(?:\.\d+)*[.)]\s*)?
    (?:[*_`]{1,2}\s*)?
    (?P<label>
        overall\s+band[\-\u2010\u2011\u2012\u2013\u2014\u2015\s]*related\s+impression
      | overall\s+band[\-\u2010\u2011\u2012\u2013\u2014\u2015\s]*like\s+estimate(?:\s+for\s+part\s*\d+(?:\s*\([^)]*\))?)?
      | overall\s+band\s+(?:estimate|approximation|score|range)(?:\s*\([^)]*\))?(?:\s+for\s+part\s*\d+(?:\s*\([^)]*\))?)?
      | overall\s+part\s*\d+\s+score
      | overall\s+rating(?:\s+for\s+part\s*\d+(?:\s*\([^)]*\))?)?
      | overall\s+(?:assessment|evaluation|summary|impression|comments?|feedback|score|rating)
      | overall
      | bottom[\-\u2010\u2011\u2012\u2013\u2014\u2015\s]*line
    )
    (?:\s*[*_`]{1,2})?
    (?!,)
    \s*(?:[:\-\u2010\u2011\u2012\u2013\u2014\u2015]\s*)?
    (?P<rest>.*?)\s*$
    """,
    flags=re.IGNORECASE | re.MULTILINE | re.VERBOSE,
)

_OVERALL_SENTENCE_RE = re.compile(
    r"^\s*(?:>\s*)?(?:[-*+]\s*)?(Overall,\s+[^\n]+)",
    flags=re.IGNORECASE | re.MULTILINE,
)

_SUMMARY_AFTER_SUGGESTIONS_RE = re.compile(
    r"""
    ^\s*(?:>\s*)?(?:[-*+]\s*)?(?:\#{1,6}\s*)?(?:\d+(?:\.\d+)*[.)]\s*)?
    (?:[*_`]{1,2}\s*)?
    (?:suggestions(?:\s+for\s+improvement)?|recommendations|action\s+plan|next\s+steps)
    \b.*$
    """,
    flags=re.IGNORECASE | re.MULTILINE | re.VERBOSE,
)

_OVERALL_BLOCK_BOUNDARY_RE = re.compile(
    r"""
    ^\s*(?:-{3,}|_{3,}|\*{3,})\s*$
    | ^\s*(?:\#{1,6}\s*)?(?:\d+(?:\.\d+)*[.)]\s*)?(?:[A-Z][A-Za-z &/\-\u2010\u2011\u2012\u2013\u2014\u2015()0-9]{0,100})\s*$
    | ^\s*(?:\#{1,6}\s*)?(?:\d+(?:\.\d+)*[.)]\s*)?(?:[A-Z][A-Za-z &/\-\u2010\u2011\u2012\u2013\u2014\u2015()0-9]{0,100}):\s*$
    | ^\s*\|.*\|\s*$
    """,
    flags=re.IGNORECASE | re.MULTILINE | re.VERBOSE,
)


def _normalise_overall_summary_text(feedback_text: str) -> str:
    text = _normalise_feedback_for_extraction(feedback_text)
    text = text.replace("\u202f", " ").replace("\u00a0", " ")
    # The original normaliser handles **bold**, but some feedback uses *single italic* labels.
    text = re.sub(r"(?m)^\s*\*([^*\n]{1,180}?)\*\s*:", r"\1:", text)
    return text


def _clean_overall_summary(value: str) -> str:
    return _clean_extracted_section(value).lstrip(":,; ").strip()


def _next_overall_boundary(text: str, start: int) -> int:
    match = _OVERALL_BLOCK_BOUNDARY_RE.search(text, start)
    return match.start() if match else len(text)


def _collect_block_after_heading(text: str, start: int) -> str:
    position = start
    while position < len(text) and text[position] in " \t\n\r":
        position += 1
    return _clean_overall_summary(text[position:_next_overall_boundary(text, position)])


def _overall_summary_candidates(text: str) -> list[dict[str, str | int]]:
    candidates: list[dict[str, str | int]] = []

    for match in _OVERALL_LABEL_LINE_RE.finditer(text):
        rest = match.group("rest").strip()
        if rest and not re.fullmatch(r"[*_`\s]+", rest):
            value = _clean_overall_summary(rest)
        else:
            value = _collect_block_after_heading(text, match.end())
        if value:
            candidates.append(
                {"start": match.start(), "label": match.group("label"), "value": value}
            )

    # Sentence form used in many generated blocks: "Overall, the candidate..."
    for match in _OVERALL_SENTENCE_RE.finditer(text):
        candidates.append(
            {"start": match.start(), "label": "overall sentence", "value": _clean_overall_summary(match.group(1))}
        )

    candidates.sort(key=lambda item: int(item["start"]))
    return candidates


def _closing_summary_after_last_suggestions(text: str, last_suggestions_end: int) -> str:
    after_suggestions = text[last_suggestions_end:]

    # Best case: a real Overall label/sentence appears after the final suggestions block.
    candidates = _overall_summary_candidates(after_suggestions)
    if candidates:
        return str(candidates[0]["value"])

    # Some outputs end with an unlabelled closing paragraph after Suggestions, e.g. "By focusing...".
    paragraphs = [
        _clean_overall_summary(part)
        for part in re.split(r"\n\s*\n", after_suggestions)
        if _clean_overall_summary(part)
    ]
    usable: list[str] = []
    for paragraph in paragraphs:
        if re.match(r"^(?:\d+\.|[-*]\s|\|)", paragraph):
            continue
        if re.match(
            r"(?i)^(?:q:|a:|example|sample|suggested|answer structure|practice activities|estimated band)",
            paragraph,
        ):
            continue
        if len(paragraph) < 40:
            continue
        usable.append(paragraph)

    return usable[-1] if usable else ""


def _rank_overall_candidate(candidate: dict[str, str | int], index: int) -> float:
    label = str(candidate.get("label", "")).lower()
    score = float(index) / 1000.0

    # Prefer comprehensive labels over skill-level labels like plain "Overall:" under Grammar.
    if any(
        keyword in label
        for keyword in (
            "band",
            "score",
            "rating",
            "assessment",
            "evaluation",
            "summary",
            "impression",
            "comment",
        )
    ):
        score += 10.0
    if label.strip() == "overall":
        score -= 2.0
    return score


def extractOverallFeedback(feedbackText: str) -> str:
    """Return the summary Overall feedback for the table.

    Priority:
    1. the first Overall-like summary after the LAST Suggestions/Recommendations block;
    2. an unlabelled closing paragraph after the LAST Suggestions/Recommendations block;
    3. the strongest Overall-like heading elsewhere, such as Overall impression or Overall Band Estimate.
    """
    normalised = _normalise_overall_summary_text(feedbackText)

    suggestion_matches = list(_SUMMARY_AFTER_SUGGESTIONS_RE.finditer(normalised))
    if suggestion_matches:
        after_suggestions = _closing_summary_after_last_suggestions(
            normalised,
            suggestion_matches[-1].end(),
        )
        if after_suggestions:
            return after_suggestions

    candidates = _overall_summary_candidates(normalised)
    if candidates:
        return str(
            max(
                enumerate(candidates),
                key=lambda item: _rank_overall_candidate(item[1], item[0]),
            )[1]["value"]
        )

    # Compatibility fallback for any remaining "Overall, ..." line not caught above.
    match = re.search(r"(?i)(?:^|\n)\s*(overall,\s*[^\n]+)", normalised)
    return _clean_overall_summary(match.group(1)) if match else ""

def extractIeltsScores(feedbackText: str) -> dict[str, str]:
    """Return IELTS Speaking skill sections parsed from a feedback block."""
    targets = {
        "Grammar": {"grammar"},
        "Fluency & Coherence": {"fluency & coherence"},
        "Lexical Resource (Vocabulary)": {"lexical resource (vocabulary)"},
        "Pronunciation": {"pronunciation"},
    }
    extracted: dict[str, str] = {}
    for display_key, canonical_names in targets.items():
        value = _extract_labelled_section(feedbackText, canonical_names)
        if not value:
            value = _extract_markdown_table_row(feedbackText, canonical_names)
        extracted[display_key] = value
    return extracted


def _feedback_text_from_entry(entry: dict[str, Any]) -> str:
    return _as_text(entry.get("feedback_raw") or entry.get("feedback") or entry.get("feedback_text"))


def answer_rows(entries: Iterable[dict[str, Any]], table_mode: str | None = "short") -> list[dict[str, str]]:
    mode = normalize_table_mode(table_mode)
    rows: list[dict[str, str]] = []
    for entry in sorted_answer_entries(entries):
        feedback_text = _feedback_text_from_entry(entry)
        overall = extractOverallFeedback(feedback_text)
        row: dict[str, str] = {
            "question": _as_text(entry.get("question")),
            "voice record": _as_text(entry.get("wav_path") or entry.get("audio")),
            "transcript": _as_text(entry.get("transcript")),
            "feedback": overall or "[Overall section not found]",
            "proofread version": _as_text(
                entry.get("proofread_text") or entry.get("proofread_version")
            ),
        }
        if mode == "long":
            scores = extractIeltsScores(feedback_text)
            row.update(
                {
                    "grammar": scores.get("Grammar", "") or "[Not found]",
                    "fluency & coherence": scores.get("Fluency & Coherence", "") or "[Not found]",
                    "lexical resource (vocabulary)": scores.get("Lexical Resource (Vocabulary)", "") or "[Not found]",
                    "pronunciation": scores.get("Pronunciation", "") or "[Not found]",
                }
            )
        rows.append(row)
    return rows


def _markdown_cell(value: str) -> str:
    value = _as_text(value)
    value = value.replace("|", "\\|")
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    return "<br>".join(line.strip() for line in value.split("\n") if line.strip())


def build_markdown_table(entries: Iterable[dict[str, Any]], table_mode: str | None = "short") -> str:
    mode = normalize_table_mode(table_mode)
    rows = answer_rows(entries, mode)
    keys = table_headers(mode)
    labels = display_headers(mode)
    lines = [
        "| " + " | ".join(labels) + " |",
        "| " + " | ".join("---" for _ in labels) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(_markdown_cell(row.get(key, "")) for key in keys) + " |")
    return "\n".join(lines)


def write_feedback_csv(
    entries: Iterable[dict[str, Any]],
    output_path: str | Path,
    *,
    table_mode: str | None = "short",
) -> Path:
    mode = normalize_table_mode(table_mode)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = answer_rows(entries, mode)
    with path.open("w", encoding="utf-8-sig", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=table_headers(mode))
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


def _column_width_css(column_count: int, table_mode: str) -> str:
    if table_mode == "long":
        widths = ["11%", "10%", "15%", "16%", "13%", "12%", "14%", "14%", "11%"]
    else:
        widths = ["16%", "14%", "22%", "30%", "18%"]
    lines = []
    for index in range(1, min(column_count, len(widths)) + 1):
        lines.append(f"    th:nth-child({index}), td:nth-child({index}) {{ width: {widths[index - 1]}; }}")
    return "\n".join(lines)


def write_feedback_html(
    entries: Iterable[dict[str, Any]],
    output_path: str | Path,
    *,
    title: str = "IELTS Speaking Feedback Table",
    table_mode: str | None = "short",
) -> Path:
    mode = normalize_table_mode(table_mode)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = answer_rows(entries, mode)
    keys = table_headers(mode)
    labels = display_headers(mode)

    header_html = "".join(f"<th>{html.escape(label)}</th>" for label in labels)
    row_html = []
    for row in rows:
        cells = []
        for key in keys:
            if key == "voice record":
                cells.append(f"<td>{_audio_html(row.get(key, ''))}</td>")
            else:
                cells.append(f"<td>{_html_cell(row.get(key, ''))}</td>")
        row_html.append("<tr>" + "".join(cells) + "</tr>")

    min_width = "1900px" if mode == "long" else "1200px"
    column_css = _column_width_css(len(keys), mode)
    mode_label = "Long Table" if mode == "long" else "Short Table"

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
      margin: 0 0 8px;
      font-size: 24px;
      font-weight: 700;
    }}
    .mode-label {{
      margin: 0 0 18px;
      color: #526071;
      font-size: 14px;
    }}
    .table-wrap {{
      overflow-x: auto;
      background: #ffffff;
      border: 1px solid #d8dee8;
    }}
    table {{
      width: 100%;
      min-width: {min_width};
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
{column_css}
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
  <div class="mode-label">{html.escape(mode_label)}</div>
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
        fp.write(_feedback_text_from_entry(entry) + "\n\n")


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
    long_csv_path = folder / "feedback_table_long.csv"
    long_html_path = folder / "feedback_table_long.html"

    write_feedback_csv(ordered_entries, csv_path, table_mode="short")
    write_feedback_html(ordered_entries, html_path, table_mode="short")
    write_feedback_csv(ordered_entries, long_csv_path, table_mode="long")
    write_feedback_html(ordered_entries, long_html_path, table_mode="long")

    with feedback_path.open("w", encoding="utf-8") as fp:
        fp.write("SPEAKING ANSWER TABLE\n")
        fp.write(build_markdown_table(ordered_entries, table_mode="short"))
        fp.write("\n\nLONG SPEAKING ANSWER TABLE\n")
        fp.write(build_markdown_table(ordered_entries, table_mode="long"))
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
        "feedback_long_csv": long_csv_path,
        "feedback_long_html": long_html_path,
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
                "wav_path": field("Audio") or field("Voice record"),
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
    csv_path = write_feedback_csv(entries, destination / f"{output_stem}.csv", table_mode="short")
    html_path = write_feedback_html(
        entries,
        destination / f"{output_stem}.html",
        title=f"IELTS Speaking Feedback Table - {source.name}",
        table_mode="short",
    )
    long_csv_path = write_feedback_csv(
        entries,
        destination / f"{output_stem}_long.csv",
        table_mode="long",
    )
    long_html_path = write_feedback_html(
        entries,
        destination / f"{output_stem}_long.html",
        title=f"IELTS Speaking Feedback Table - {source.name}",
        table_mode="long",
    )
    markdown_path = destination / f"{output_stem}.md"
    markdown_path.write_text(build_markdown_table(entries, table_mode="short"), encoding="utf-8")
    long_markdown_path = destination / f"{output_stem}_long.md"
    long_markdown_path.write_text(build_markdown_table(entries, table_mode="long"), encoding="utf-8")

    return {
        "feedback_txt": source,
        "feedback_csv": csv_path,
        "feedback_html": html_path,
        "feedback_long_csv": long_csv_path,
        "feedback_long_html": long_html_path,
        "feedback_markdown": markdown_path,
        "feedback_long_markdown": long_markdown_path,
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
