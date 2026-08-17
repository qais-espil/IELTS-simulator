"""Stage 2 IELTS Task 1 report generation from an exact Modal evaluation.

Stage 1 is the Modal GPT-OSS 20B + LoRA scorer. This module never rescales,
recalculates, or replaces its result. It parses the scorer's plain-text output,
asks Ollama Cloud for additional teaching detail, and returns one combined
object containing both the original Modal evaluation and the new report.

Set ``OLLAMA_AUTH`` before using Ollama Cloud. No token is stored in this file.
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor, Twips


MODEL_NAME = "gpt-oss:120b"
OLLAMA_HOST = "https://ollama.com"
DEFAULT_REPORT_JSON = "latest_task1_detailed_report.json"
DEFAULT_REPORT_DOCX = "latest_task1_detailed_report.docx"

CRITERIA = (
    "task_response",
    "coherence_and_cohesion",
    "lexical_resource",
    "grammatical_range_and_accuracy",
)

SCORE_KEYS = (
    "task_response_score",
    "coherence_cohesion_score",
    "lexical_resource_score",
    "grammar_score",
    "final_band_score",
)

MODAL_EVALUATION_PATTERN = re.compile(
    r"\A[ \t\r\n]*IELTS Writing Task 1 Evaluation[ \t]*\r?\n"
    r"[ \t\r\n]*Task Response Score:[ \t]*(?P<task_response_score>[-+]?\d+(?:\.\d+)?)[ \t]*\r?\n"
    r"[ \t]*Task Response Feedback:[ \t]*(?P<task_response_feedback>.*?)"
    r"(?=^Coherence and Cohesion Score:)"
    r"^Coherence and Cohesion Score:[ \t]*(?P<coherence_cohesion_score>[-+]?\d+(?:\.\d+)?)[ \t]*\r?\n"
    r"[ \t]*Coherence and Cohesion Feedback:[ \t]*(?P<coherence_cohesion_feedback>.*?)"
    r"(?=^Lexical Resource Score:)"
    r"^Lexical Resource Score:[ \t]*(?P<lexical_resource_score>[-+]?\d+(?:\.\d+)?)[ \t]*\r?\n"
    r"[ \t]*Lexical Resource Feedback:[ \t]*(?P<lexical_resource_feedback>.*?)"
    r"(?=^Grammatical Range and Accuracy Score:)"
    r"^Grammatical Range and Accuracy Score:[ \t]*(?P<grammar_score>[-+]?\d+(?:\.\d+)?)[ \t]*\r?\n"
    r"[ \t]*Grammatical Range and Accuracy Feedback:[ \t]*(?P<grammar_feedback>.*?)"
    r"(?=^Final Band Score:)"
    r"^Final Band Score:[ \t]*(?P<final_band_score>[-+]?\d+(?:\.\d+)?)[ \t\r\n]*\Z",
    flags=re.DOTALL | re.MULTILINE,
)


def _score_from_text(value: str) -> int | float:
    """Keep integer spelling as int and decimal spelling as float."""
    return float(value) if "." in value else int(value)


def parse_modal_evaluation(modal_output: str) -> dict[str, Any]:
    """Parse the exact Stage 1 text without changing or recalculating scores.

    The returned dictionary contains only values read from the Modal output.
    Internal whitespace inside feedback is preserved; only boundary whitespace
    between fields is removed.
    """
    if not isinstance(modal_output, str) or not modal_output:
        raise ValueError("Modal evaluation must be a non-empty string.")

    match = MODAL_EVALUATION_PATTERN.fullmatch(modal_output)
    if match is None:
        raise ValueError(
            "Modal evaluation does not match the required IELTS Task 1 format. "
            "Stage 2 was not started and no scores were changed."
        )

    return {
        "task_response_score": _score_from_text(match.group("task_response_score")),
        "task_response_feedback": match.group("task_response_feedback").strip(),
        "coherence_cohesion_score": _score_from_text(
            match.group("coherence_cohesion_score")
        ),
        "coherence_cohesion_feedback": match.group(
            "coherence_cohesion_feedback"
        ).strip(),
        "lexical_resource_score": _score_from_text(
            match.group("lexical_resource_score")
        ),
        "lexical_resource_feedback": match.group(
            "lexical_resource_feedback"
        ).strip(),
        "grammar_score": _score_from_text(match.group("grammar_score")),
        "grammar_feedback": match.group("grammar_feedback").strip(),
        "final_band_score": _score_from_text(match.group("final_band_score")),
    }


CORRECTION_RUN_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "text": {"type": "string"},
        "type": {"type": "string", "enum": ["normal", "delete", "insert"]},
    },
    "required": ["text", "type"],
}

CRITERION_TEXT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {key: {"type": "string"} for key in CRITERIA},
    "required": list(CRITERIA),
}

MISTAKE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "quoted_text": {"type": "string"},
        "problem": {"type": "string"},
        "fix": {"type": "string"},
    },
    "required": ["quoted_text", "problem", "fix"],
}

REPORT_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "report_title": {"type": "string"},
        "task_type": {"type": "string"},
        "topic": {"type": "string"},
        "given_scores": CRITERION_TEXT_SCHEMA,
        "given_feedback": CRITERION_TEXT_SCHEMA,
        "word_count": {
            "type": "object",
            "properties": {
                "original": {"type": "integer"},
                "corrected_essay": {"type": "integer"},
                "improved_full_essay": {"type": "integer"},
                "original_meets_150_words": {"type": "boolean"},
                "improved_meets_150_words": {"type": "boolean"},
            },
            "required": [
                "original",
                "corrected_essay",
                "improved_full_essay",
                "original_meets_150_words",
                "improved_meets_150_words",
            ],
        },
        "simple_explanation": CRITERION_TEXT_SCHEMA,
        "corrected_essay": {"type": "string"},
        "sentence_analysis": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "sentence_number": {"type": "integer"},
                    "original_sentence": {"type": "string"},
                    "status": {"type": "string"},
                    "problems": {"type": "array", "items": {"type": "string"}},
                    "correction": {"type": "string"},
                    "why_better": {"type": "string"},
                    "correction_runs": {
                        "type": "array",
                        "items": CORRECTION_RUN_SCHEMA,
                    },
                },
                "required": [
                    "sentence_number",
                    "original_sentence",
                    "status",
                    "problems",
                    "correction",
                    "why_better",
                    "correction_runs",
                ],
            },
        },
        "mistakes_by_category": {
            "type": "object",
            "properties": {
                key: {"type": "array", "items": MISTAKE_SCHEMA}
                for key in CRITERIA
            },
            "required": list(CRITERIA),
        },
        "biggest_score_reducing_mistakes": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "mistake": {"type": "string"},
                    "why_it_hurt": {"type": "string"},
                },
                "required": ["mistake", "why_it_hurt"],
            },
        },
        "improved_full_essay": {"type": "string"},
        "practical_advice": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "report_title",
        "task_type",
        "topic",
        "given_scores",
        "given_feedback",
        "word_count",
        "simple_explanation",
        "corrected_essay",
        "sentence_analysis",
        "mistakes_by_category",
        "biggest_score_reducing_mistakes",
        "improved_full_essay",
        "practical_advice",
    ],
}

PROMPT_TEMPLATE = """
You are Stage 2 of an IELTS Writing Task 1 feedback pipeline.

Stage 1 is a Modal GPT-OSS 20B + LoRA scorer. Its evaluation is authoritative.
Do not replace it, rescore the essay, calculate scores, round scores, or modify
any score or feedback. Add teaching detail only.

IMPORTANT RULES:
- Copy the supplied scores and feedback exactly into given_scores and given_feedback.
- Do not create any new band score.
- Quote the student's exact words when explaining problems.
- Be specific, practical, and clear.
- Use the task prompt and visual description when checking factual accuracy.
- Keep the output in valid JSON only, with no markdown or outside comments.
- Include punctuation fixes in sentence corrections.
- The improved_full_essay must be at least 150 words.
- Use neutral IELTS Academic Task 1 language.
- In correction_runs, normal is unchanged text, delete is removed text, and
  insert is replacement text. Keep runs in reading order.

Return data matching this JSON schema exactly:
{schema_json}

TASK PROMPT
{topic}

VISUAL DESCRIPTION
{image_description}

STUDENT ESSAY
{essay}

AUTHORITATIVE MODAL EVALUATION - COPY, DO NOT ALTER
{modal_output}

PARSED MODAL VALUES - COPY, DO NOT ALTER
{parsed_evaluation}
""".strip()


def count_words(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text or ""))


def split_sentences(text: str) -> list[str]:
    compact = re.sub(r"\s+", " ", text or "").strip()
    if not compact:
        return []
    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", compact)
        if sentence.strip()
    ]


def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def safe_json_loads(raw: str) -> dict[str, Any]:
    raw = raw.strip()
    try:
        value = json.loads(raw)
    except json.JSONDecodeError:
        fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", raw, re.DOTALL)
        if fenced:
            value = json.loads(fenced.group(1))
        else:
            obj = re.search(r"(\{.*\})", raw, re.DOTALL)
            if not obj:
                raise ValueError("Could not parse Stage 2 output as JSON.")
            value = json.loads(obj.group(1))

    if not isinstance(value, dict):
        raise ValueError("Stage 2 returned JSON that is not an object.")
    return value


def word_level_diff_runs(original: str, corrected: str) -> list[dict[str, str]]:
    original_tokens = re.findall(r"\S+|\s+", original)
    corrected_tokens = re.findall(r"\S+|\s+", corrected)
    matcher = difflib.SequenceMatcher(a=original_tokens, b=corrected_tokens)
    runs: list[dict[str, str]] = []

    def add_run(text: str, run_type: str) -> None:
        if not text:
            return
        if runs and runs[-1]["type"] == run_type:
            runs[-1]["text"] += text
        else:
            runs.append({"text": text, "type": run_type})

    for tag, left_start, left_end, right_start, right_end in matcher.get_opcodes():
        left = "".join(original_tokens[left_start:left_end])
        right = "".join(corrected_tokens[right_start:right_end])
        if tag == "equal":
            add_run(left, "normal")
        elif tag == "delete":
            add_run(left, "delete")
        elif tag == "insert":
            add_run(right, "insert")
        else:
            add_run(left, "delete")
            add_run(right, "insert")
    return runs


def _modal_report_values(evaluation: dict[str, Any]) -> tuple[dict[str, str], dict[str, str]]:
    scores = {
        "task_response": str(evaluation["task_response_score"]),
        "coherence_and_cohesion": str(evaluation["coherence_cohesion_score"]),
        "lexical_resource": str(evaluation["lexical_resource_score"]),
        "grammatical_range_and_accuracy": str(evaluation["grammar_score"]),
    }
    feedback = {
        "task_response": evaluation["task_response_feedback"],
        "coherence_and_cohesion": evaluation["coherence_cohesion_feedback"],
        "lexical_resource": evaluation["lexical_resource_feedback"],
        "grammatical_range_and_accuracy": evaluation["grammar_feedback"],
    }
    return scores, feedback


def normalize_report(
    data: dict[str, Any],
    topic: str,
    essay: str,
    evaluation: dict[str, Any],
) -> dict[str, Any]:
    """Normalize Stage 2 structure and restore authoritative Modal values."""
    original_sentences = split_sentences(essay)
    data.setdefault("report_title", "IELTS Writing Task 1 Detailed Report")
    data.setdefault("task_type", "Academic Writing Task 1")
    data["topic"] = topic

    modal_scores, modal_feedback = _modal_report_values(evaluation)
    data["given_scores"] = modal_scores
    data["given_feedback"] = modal_feedback

    old_simple = data.pop("simple_feedback_explanation", None)
    data.setdefault("simple_explanation", old_simple or {})
    for key in CRITERIA:
        data["simple_explanation"].setdefault(key, "")

    old_sentences = data.pop("sentence_breakdown", None)
    data.setdefault("sentence_analysis", old_sentences or [])
    if not data["sentence_analysis"]:
        for number, sentence in enumerate(original_sentences, start=1):
            data["sentence_analysis"].append(
                {
                    "sentence_number": number,
                    "original_sentence": sentence,
                    "status": "not analysed",
                    "problems": ["No sentence analysis was returned by Stage 2."],
                    "correction": sentence,
                    "why_better": "",
                    "correction_runs": [{"text": sentence, "type": "normal"}],
                }
            )

    for index, item in enumerate(data["sentence_analysis"], start=1):
        original = (
            original_sentences[index - 1]
            if index - 1 < len(original_sentences)
            else ""
        )
        item.setdefault("sentence_number", index)
        item.setdefault("original_sentence", original)
        item.setdefault("status", "problematic")
        item.setdefault("problems", [])
        item.setdefault("correction", item["original_sentence"])
        item.setdefault("why_better", "")
        if not item.get("correction_runs"):
            item["correction_runs"] = word_level_diff_runs(
                item["original_sentence"], item["correction"]
            )

    old_corrected = data.pop("inline_corrected_essay_plain", None)
    data.setdefault("corrected_essay", old_corrected or "")
    if not clean_text(data["corrected_essay"]):
        data["corrected_essay"] = " ".join(
            clean_text(item.get("correction", ""))
            for item in data["sentence_analysis"]
            if clean_text(item.get("correction", ""))
        )

    data.setdefault("mistakes_by_category", {})
    for key in CRITERIA:
        data["mistakes_by_category"].setdefault(key, [])
    data.setdefault("biggest_score_reducing_mistakes", [])
    data.setdefault("improved_full_essay", data["corrected_essay"])
    old_advice = data.pop("what_i_should_do_next_time", None)
    data.setdefault("practical_advice", old_advice or [])

    data["word_count"] = {
        "original": count_words(essay),
        "corrected_essay": count_words(data["corrected_essay"]),
        "improved_full_essay": count_words(data["improved_full_essay"]),
        "original_meets_150_words": count_words(essay) >= 150,
        "improved_meets_150_words": count_words(data["improved_full_essay"]) >= 150,
    }
    return data


def create_ollama_client() -> Any:
    token = os.getenv("OLLAMA_AUTH", "").strip()
    if not token:
        raise RuntimeError(
            "Missing OLLAMA_AUTH environment variable. Modal evaluation was "
            "preserved, but Stage 2 could not start."
        )

    from ollama import Client

    return Client(
        host=OLLAMA_HOST,
        headers={"Authorization": f"Bearer {token}"},
    )


def generate_report(
    client: Any,
    model: str,
    topic: str,
    image_description: str,
    essay: str,
    modal_output: str,
    evaluation: dict[str, Any],
) -> dict[str, Any]:
    prompt = PROMPT_TEMPLATE.format(
        schema_json=json.dumps(REPORT_SCHEMA, ensure_ascii=False),
        topic=topic,
        image_description=image_description,
        essay=essay,
        modal_output=modal_output,
        parsed_evaluation=json.dumps(evaluation, ensure_ascii=False, indent=2),
    )
    response = client.chat(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        format=REPORT_SCHEMA,
        options={"temperature": 0},
    )
    content = response["message"]["content"]
    return normalize_report(safe_json_loads(content), topic, essay, evaluation)


def _set_style_font(style: Any, name: str, size: float, color: str | None = None) -> None:
    style.font.name = name
    style.font.size = Pt(size)
    style._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:ascii"), name)
    style._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:hAnsi"), name)
    if color:
        style.font.color.rgb = RGBColor.from_string(color)


def _set_paragraph_tokens(
    style: Any,
    before: float,
    after: float,
    line_spacing: float,
) -> None:
    style.paragraph_format.space_before = Pt(before)
    style.paragraph_format.space_after = Pt(after)
    style.paragraph_format.line_spacing = line_spacing


def _add_page_field(paragraph: Any) -> None:
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend((begin, instruction, separate, text, end))


def set_document_defaults(doc: Document) -> None:
    """Apply the compact_reference_guide design preset exactly."""
    section = doc.sections[0]
    section.orientation = WD_ORIENT.PORTRAIT
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    normal = doc.styles["Normal"]
    _set_style_font(normal, "Calibri", 11)
    _set_paragraph_tokens(normal, before=0, after=6, line_spacing=1.25)

    title = doc.styles["Title"]
    _set_style_font(title, "Calibri", 22, "0B2545")
    title.font.bold = True
    _set_paragraph_tokens(title, before=0, after=4, line_spacing=1.0)

    subtitle = doc.styles["Subtitle"]
    _set_style_font(subtitle, "Calibri", 11, "555555")
    _set_paragraph_tokens(subtitle, before=0, after=18, line_spacing=1.0)

    heading_tokens = {
        "Heading 1": (16, "2E74B5", 18, 10),
        "Heading 2": (13, "2E74B5", 14, 7),
        "Heading 3": (12, "1F4D78", 10, 5),
    }
    for name, (size, color, before, after) in heading_tokens.items():
        style = doc.styles[name]
        _set_style_font(style, "Calibri", size, color)
        style.font.bold = True
        _set_paragraph_tokens(style, before, after, 1.0)
        style.paragraph_format.keep_with_next = True

    bullet = doc.styles["List Bullet"]
    _set_style_font(bullet, "Calibri", 11)
    _set_paragraph_tokens(bullet, before=0, after=4, line_spacing=1.25)
    bullet.paragraph_format.left_indent = Inches(0.375)
    bullet.paragraph_format.first_line_indent = Inches(-0.188)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer.paragraph_format.space_after = Pt(0)
    prefix = footer.add_run("IELTS Task 1 Detailed Report | Page ")
    prefix.font.name = "Calibri"
    prefix.font.size = Pt(9)
    prefix.font.color.rgb = RGBColor.from_string("666666")
    _add_page_field(footer)


def shade_cell(cell: Any, fill: str) -> None:
    properties = cell._tc.get_or_add_tcPr()
    shading = properties.find(qn("w:shd"))
    if shading is None:
        shading = OxmlElement("w:shd")
        properties.append(shading)
    shading.set(qn("w:fill"), fill)


def set_cell_margins(
    cell: Any,
    top: int = 80,
    start: int = 120,
    bottom: int = 80,
    end: int = 120,
) -> None:
    properties = cell._tc.get_or_add_tcPr()
    margins = properties.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        properties.append(margins)
    for side, value in (
        ("top", top),
        ("start", start),
        ("bottom", bottom),
        ("end", end),
    ):
        node = margins.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            margins.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_geometry(table: Any, widths_dxa: list[int], indent_dxa: int = 120) -> None:
    if sum(widths_dxa) != 9360:
        raise ValueError("Table column widths must total 9360 DXA.")
    if any(len(row.cells) != len(widths_dxa) for row in table.rows):
        raise ValueError("Table rows do not match the requested column geometry.")

    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    properties = table._tbl.tblPr

    width = properties.first_child_found_in("w:tblW")
    if width is None:
        width = OxmlElement("w:tblW")
        properties.append(width)
    width.set(qn("w:w"), "9360")
    width.set(qn("w:type"), "dxa")

    indent = properties.first_child_found_in("w:tblInd")
    if indent is None:
        indent = OxmlElement("w:tblInd")
        properties.append(indent)
    indent.set(qn("w:w"), str(indent_dxa))
    indent.set(qn("w:type"), "dxa")

    layout = properties.first_child_found_in("w:tblLayout")
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        properties.append(layout)
    layout.set(qn("w:type"), "fixed")

    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for column_width in widths_dxa:
        column = OxmlElement("w:gridCol")
        column.set(qn("w:w"), str(column_width))
        grid.append(column)

    for row in table.rows:
        for cell, column_width in zip(row.cells, widths_dxa):
            cell.width = Twips(column_width)
            cell_width = cell._tc.get_or_add_tcPr().get_or_add_tcW()
            cell_width.set(qn("w:w"), str(column_width))
            cell_width.set(qn("w:type"), "dxa")
            set_cell_margins(cell)


def repeat_table_header(row: Any) -> None:
    row_properties = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    row_properties.append(header)


def add_label_paragraph(container: Any, label: str, text: str) -> None:
    paragraph = container.add_paragraph()
    label_run = paragraph.add_run(label)
    label_run.bold = True
    paragraph.add_run(str(text))


def add_correction_runs(paragraph: Any, runs: list[dict[str, str]]) -> None:
    for item in runs:
        run = paragraph.add_run(item.get("text", ""))
        run_type = item.get("type", "normal")
        if run_type == "delete":
            run.font.color.rgb = RGBColor(192, 0, 0)
            run.font.strike = True
        elif run_type == "insert":
            run.font.color.rgb = RGBColor(0, 128, 0)


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.add_run(str(item))


def build_word_report(
    data: dict[str, Any],
    original_essay: str,
    output_path: str | Path,
) -> Path:
    """Build the Stage 2 DOCX without changing any Modal score or feedback."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    doc = Document()
    set_document_defaults(doc)
    doc.core_properties.title = data.get(
        "report_title", "IELTS Writing Task 1 Detailed Report"
    )

    title = doc.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.add_run(data.get("report_title", "IELTS Writing Task 1 Detailed Report"))
    subtitle = doc.add_paragraph(style="Subtitle")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run(data.get("task_type", "Academic Writing Task 1"))

    doc.add_heading("Task", level=1)
    doc.add_paragraph(data.get("topic", ""))

    doc.add_heading("Modal Scores", level=1)
    score_table = doc.add_table(rows=1, cols=2)
    score_table.style = "Table Grid"
    header_cells = score_table.rows[0].cells
    header_cells[0].text = "Criterion"
    header_cells[1].text = "Modal score"
    for cell in header_cells:
        shade_cell(cell, "E8EEF5")
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for run in cell.paragraphs[0].runs:
            run.bold = True
    score_rows = (
        ("Task Response", data["given_scores"].get("task_response", "")),
        (
            "Coherence and Cohesion",
            data["given_scores"].get("coherence_and_cohesion", ""),
        ),
        ("Lexical Resource", data["given_scores"].get("lexical_resource", "")),
        (
            "Grammatical Range and Accuracy",
            data["given_scores"].get("grammatical_range_and_accuracy", ""),
        ),
        ("Final Band", str(data.get("final_band_score", ""))),
    )
    for label, value in score_rows:
        cells = score_table.add_row().cells
        cells[0].text = str(label)
        cells[1].text = str(value)
        cells[1].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for cell in cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_table_geometry(score_table, [7200, 2160])
    repeat_table_header(score_table.rows[0])

    doc.add_heading("Modal Feedback", level=1)
    feedback_labels = (
        ("Task Response: ", "task_response"),
        ("Coherence and Cohesion: ", "coherence_and_cohesion"),
        ("Lexical Resource: ", "lexical_resource"),
        ("Grammatical Range and Accuracy: ", "grammatical_range_and_accuracy"),
    )
    for label, key in feedback_labels:
        add_label_paragraph(doc, label, data["given_feedback"].get(key, ""))

    doc.add_heading("Simple Explanation", level=1)
    for label, key in feedback_labels:
        add_label_paragraph(doc, label, data["simple_explanation"].get(key, ""))

    doc.add_heading("Original and Corrected Essay", level=1)
    compare_table = doc.add_table(rows=2, cols=2)
    compare_table.style = "Table Grid"
    for index, label in enumerate(("Original", "Corrected")):
        cell = compare_table.rows[0].cells[index]
        cell.text = label
        shade_cell(cell, "E8EEF5")
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        cell.paragraphs[0].runs[0].bold = True
    compare_table.rows[1].cells[0].text = original_essay
    corrected_cell = compare_table.rows[1].cells[1]
    corrected_cell.text = ""
    corrected_paragraph = corrected_cell.paragraphs[0]
    for index, item in enumerate(data["sentence_analysis"]):
        if index:
            corrected_paragraph.add_run(" ")
        add_correction_runs(corrected_paragraph, item.get("correction_runs", []))
    compare_table.rows[1].cells[0].add_paragraph(
        f"Word count: {data['word_count']['original']}"
    )
    compare_table.rows[1].cells[1].add_paragraph(
        f"Word count: {data['word_count']['corrected_essay']}"
    )
    for row in compare_table.rows:
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
    set_table_geometry(compare_table, [4680, 4680])
    repeat_table_header(compare_table.rows[0])

    doc.add_page_break()
    doc.add_heading("Sentence-by-Sentence Analysis", level=1)
    for item in data["sentence_analysis"]:
        doc.add_heading(f"Sentence {item.get('sentence_number', '')}", level=2)
        add_label_paragraph(doc, "Original: ", item.get("original_sentence", ""))
        add_label_paragraph(doc, "Status: ", item.get("status", ""))
        add_label_paragraph(
            doc,
            "What is wrong: ",
            "; ".join(str(problem) for problem in item.get("problems", [])),
        )
        add_label_paragraph(doc, "Correction: ", item.get("correction", ""))
        add_label_paragraph(doc, "Why this is better: ", item.get("why_better", ""))
        correction = doc.add_paragraph()
        correction.add_run("Correction view: ").bold = True
        add_correction_runs(correction, item.get("correction_runs", []))

    doc.add_page_break()
    doc.add_heading("Mistakes by Category", level=1)
    category_labels = (
        ("task_response", "Task Response"),
        ("coherence_and_cohesion", "Coherence and Cohesion"),
        ("lexical_resource", "Lexical Resource"),
        ("grammatical_range_and_accuracy", "Grammatical Range and Accuracy"),
    )
    for key, label in category_labels:
        doc.add_heading(label, level=2)
        entries = data["mistakes_by_category"].get(key, [])
        if not entries:
            doc.add_paragraph("No additional items returned by Stage 2.")
        for entry in entries:
            add_label_paragraph(doc, "Quoted text: ", entry.get("quoted_text", ""))
            add_label_paragraph(doc, "Problem: ", entry.get("problem", ""))
            add_label_paragraph(doc, "Fix: ", entry.get("fix", ""))

    doc.add_heading("Biggest Score-Reducing Mistakes", level=1)
    biggest = data.get("biggest_score_reducing_mistakes", [])
    if not biggest:
        doc.add_paragraph("No additional items returned by Stage 2.")
    for item in biggest:
        add_label_paragraph(doc, "Mistake: ", item.get("mistake", ""))
        add_label_paragraph(doc, "Why it hurt: ", item.get("why_it_hurt", ""))

    doc.add_heading("Improved Full Essay", level=1)
    doc.add_paragraph(data.get("improved_full_essay", ""))
    doc.add_paragraph(
        f"Word count: {data['word_count']['improved_full_essay']} | "
        "Meets 150 words: "
        + ("Yes" if data["word_count"]["improved_meets_150_words"] else "No")
    )

    doc.add_heading("Practical Advice", level=1)
    advice = data.get("practical_advice", [])
    if advice:
        add_bullets(doc, advice)
    else:
        doc.add_paragraph("No additional advice returned by Stage 2.")

    doc.save(output_path)
    return output_path.resolve()


def build_combined_result(
    modal_output: str,
    evaluation: dict[str, Any],
    detailed_report: dict[str, Any],
    report_json_path: str | Path,
    report_docx_path: str | Path,
) -> dict[str, Any]:
    """Create the final object while retaining Stage 1 as the authority."""
    evaluation_with_raw = {"raw_output": modal_output, **evaluation}
    scores = {key: evaluation[key] for key in SCORE_KEYS}
    return {
        "modal_evaluation": modal_output,
        "evaluation": evaluation_with_raw,
        "scores": scores,
        "detailed_report": detailed_report,
        "report_json_path": str(Path(report_json_path).resolve()),
        "report_docx_path": str(Path(report_docx_path).resolve()),
    }


def run_stage2_pipeline(
    modal_output: str,
    topic: str,
    essay: str,
    image_description: str = "",
    output_dir: str | Path = ".",
    client: Any | None = None,
    model: str = MODEL_NAME,
    report_json_name: str = DEFAULT_REPORT_JSON,
    report_docx_name: str = DEFAULT_REPORT_DOCX,
) -> dict[str, Any]:
    """Parse Modal, generate Stage 2, write JSON/DOCX, and combine outputs."""
    evaluation = parse_modal_evaluation(modal_output)
    active_client = client if client is not None else create_ollama_client()
    detailed_report = generate_report(
        client=active_client,
        model=model,
        topic=topic,
        image_description=image_description,
        essay=essay,
        modal_output=modal_output,
        evaluation=evaluation,
    )
    detailed_report["final_band_score"] = evaluation["final_band_score"]

    output_directory = Path(output_dir).resolve()
    output_directory.mkdir(parents=True, exist_ok=True)
    json_path = output_directory / report_json_name
    docx_path = output_directory / report_docx_name
    build_word_report(detailed_report, essay, docx_path)

    combined = build_combined_result(
        modal_output=modal_output,
        evaluation=evaluation,
        detailed_report=detailed_report,
        report_json_path=json_path,
        report_docx_path=docx_path,
    )
    json_path.write_text(
        json.dumps(combined, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return combined


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a Stage 2 JSON and Word report from raw Modal output."
    )
    parser.add_argument("--modal-output-file", required=True)
    parser.add_argument("--topic", required=True)
    parser.add_argument("--essay-file", required=True)
    parser.add_argument("--image-description-file")
    parser.add_argument("--output-dir", default=".")
    args = parser.parse_args()

    modal_output = Path(args.modal_output_file).read_text(encoding="utf-8")
    essay = Path(args.essay_file).read_text(encoding="utf-8")
    image_description = ""
    if args.image_description_file:
        image_description = Path(args.image_description_file).read_text(
            encoding="utf-8"
        )

    result = run_stage2_pipeline(
        modal_output=modal_output,
        topic=args.topic,
        essay=essay,
        image_description=image_description,
        output_dir=args.output_dir,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
