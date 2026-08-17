from __future__ import annotations

from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


NAVY = "0B1530"
BLUE = "3157C8"
TEAL = "2A9D8F"
LIGHT = "EAF0FB"
MID = "D7E2F5"
DARK = RGBColor(23, 35, 63)


def _set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def _set_cell_margins(cell, top=100, start=120, bottom=100, end=120) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")



def _prevent_row_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = tr_pr.find(qn("w:cantSplit"))
    if cant_split is None:
        cant_split = OxmlElement("w:cantSplit")
        tr_pr.append(cant_split)


def _text(value: Any, fallback: str = "") -> str:
    if value is None:
        return fallback
    if isinstance(value, list):
        return "\n".join(str(item) for item in value)
    if isinstance(value, dict):
        if "text" in value:
            return str(value.get("text") or fallback)
        return "\n".join(f"{key}: {val}" for key, val in value.items())
    return str(value).strip() or fallback


def _add_heading(doc: Document, text: str, level: int = 1) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(10 if level == 1 else 6)
    paragraph.paragraph_format.space_after = Pt(5)
    run = paragraph.add_run(text)
    run.bold = True
    run.font.name = "Aptos Display"
    run.font.size = Pt(16 if level == 1 else 12)
    run.font.color.rgb = RGBColor(49, 87, 200) if level == 1 else DARK


def _add_body(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(6)
    paragraph.paragraph_format.line_spacing = 1.08
    run = paragraph.add_run(text or "-")
    run.font.name = "Aptos"
    run.font.size = Pt(10.5)
    run.font.color.rgb = DARK


def _add_bullets(doc: Document, items: list[Any]) -> None:
    for item in items or []:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(str(item))
        run.font.name = "Aptos"
        run.font.size = Pt(10.5)
        run.font.color.rgb = DARK


def save_word_report(destination: str | Path, result: dict[str, Any]) -> Path:
    path = Path(destination).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)

    styles = doc.styles
    styles["Normal"].font.name = "Aptos"
    styles["Normal"].font.size = Pt(10.5)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(4)
    r = title.add_run("IELTS Speaking Feedback Report")
    r.bold = True
    r.font.name = "Aptos Display"
    r.font.size = Pt(24)
    r.font.color.rgb = RGBColor(11, 21, 48)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(16)
    rr = subtitle.add_run(f"Cambridge Speaking Test {result.get('test_number', '')}")
    rr.font.name = "Aptos"
    rr.font.size = Pt(11)
    rr.font.color.rgb = RGBColor(91, 108, 143)

    overall = result.get("overall_band", "-")
    bands = result.get("bands") or {}
    score_table = doc.add_table(rows=2, cols=5)
    score_table.autofit = False
    headers = ["Overall", "Fluency & Coherence", "Lexical Resource", "Grammar", "Pronunciation"]
    keys = [None, "fluency_coherence", "lexical_resource", "grammar", "pronunciation"]
    widths = [0.95, 1.55, 1.35, 1.15, 1.15]
    for col, width in enumerate(widths):
        for row in score_table.rows:
            row.cells[col].width = Inches(width)
    for col, header in enumerate(headers):
        cell = score_table.cell(0, col)
        cell.text = header
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        _set_cell_shading(cell, NAVY)
        _set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.runs[0]
        run.bold = True
        run.font.name = "Aptos"
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(255, 255, 255)

        value = overall if keys[col] is None else (bands.get(keys[col]) or {}).get("band", "-")
        value_cell = score_table.cell(1, col)
        value_cell.text = str(value)
        value_cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        _set_cell_shading(value_cell, LIGHT if col else MID)
        _set_cell_margins(value_cell, top=150, bottom=150)
        vp = value_cell.paragraphs[0]
        vp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        vr = vp.runs[0]
        vr.bold = True
        vr.font.name = "Aptos Display"
        vr.font.size = Pt(16 if col == 0 else 14)
        vr.font.color.rgb = RGBColor(49, 87, 200)

    _add_heading(doc, "Overall Summary")
    _add_body(
        doc,
        _text(
            result.get("overall_long_report") or result.get("overall_short_summary"),
            "No overall summary was returned.",
        ),
    )

    strengths = list(result.get("strengths") or [])
    weaknesses = list(result.get("weaknesses") or [])
    suggestions = list(result.get("actionable_suggestions") or [])
    if strengths:
        _add_heading(doc, "Strengths", 2)
        _add_bullets(doc, strengths)
    if weaknesses:
        _add_heading(doc, "Main Problems", 2)
        _add_bullets(doc, weaknesses)
    if suggestions:
        _add_heading(doc, "How to Improve", 2)
        _add_bullets(doc, suggestions)

    _add_heading(doc, "Criterion Detail")
    criterion_titles = [
        ("fluency_coherence", "Fluency & Coherence"),
        ("lexical_resource", "Lexical Resource"),
        ("grammar", "Grammatical Range & Accuracy"),
        ("pronunciation", "Pronunciation"),
    ]
    for key, title_text in criterion_titles:
        criterion = bands.get(key) or {}
        _add_heading(doc, f"{title_text} - Band {criterion.get('band', '-')}", 2)
        evidence = list(criterion.get("evidence") or [])
        if evidence:
            _add_bullets(doc, evidence)
        advice = _text(criterion.get("advice"))
        if advice:
            _add_body(doc, f"Advice: {advice}")

    answers = sorted(result.get("answers") or [], key=lambda item: int(item.get("answer_index", 0)))
    if answers:
        _add_heading(doc, "Per-Answer Feedback")
    for answer in answers:
        number = int(answer.get("answer_index", 0)) + 1
        part = _text(answer.get("part"))
        question = _text(answer.get("question"))
        transcript = _text(answer.get("transcript"), "[Transcript unavailable]")
        feedback = answer.get("feedback") or {}

        _add_heading(doc, f"Answer {number} - {part}", 2)
        _add_body(doc, f"Question: {question}")
        _add_body(doc, f"Transcript: {transcript}")
        _add_body(doc, f"Short feedback: {_text(feedback.get('short_feedback'), '[Not available]')}")
        _add_body(doc, f"Proofread version: {_text(feedback.get('proofread_version'), '[Not available]')}")

        detail_table = doc.add_table(rows=4, cols=2)
        detail_table.autofit = False
        labels = [
            ("Grammar", "grammar"),
            ("Fluency & Coherence", "fluency_coherence"),
            ("Lexical Resource", "lexical_resource"),
            ("Pronunciation", "pronunciation"),
        ]
        for row_idx, (label, key) in enumerate(labels):
            _prevent_row_split(detail_table.rows[row_idx])
            left = detail_table.cell(row_idx, 0)
            right = detail_table.cell(row_idx, 1)
            left.width = Inches(1.55)
            right.width = Inches(5.35)
            left.text = label
            right.text = _text(feedback.get(key), "[Not available]")
            left.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            right.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            _set_cell_shading(left, LIGHT)
            _set_cell_margins(left)
            _set_cell_margins(right)
            lr = left.paragraphs[0].runs[0]
            lr.bold = True
            lr.font.name = "Aptos"
            lr.font.size = Pt(9.5)
            lr.font.color.rgb = DARK
            rr = right.paragraphs[0].runs[0]
            rr.font.name = "Aptos"
            rr.font.size = Pt(9.5)
            rr.font.color.rgb = DARK
        doc.add_paragraph().paragraph_format.space_after = Pt(2)

    doc.save(path)
    return path
