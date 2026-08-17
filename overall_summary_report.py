from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Iterable


SUMMARY_FILENAME = "Overall Summary.xlsx"
SUMMARY_AUDIO_FILENAME = "Overall Summary.wav"


def _band_value(value: Any) -> float | None:
    try:
        band = float(value)
    except (TypeError, ValueError):
        return None
    return band if 0.0 <= band <= 9.0 else None


def _spoken_band(value: Any) -> str:
    band = _band_value(value)
    return f"band {band:g}" if band is not None else "not available"


def build_spoken_summary(rows: Iterable[dict[str, Any]]) -> str:
    """Build the exact narration stored in the workbook and spoken by TTS."""
    sentences = ["IELTS Cambridge 16 overall summary."]
    for row in rows:
        test_number = int(row.get("test_number", 0))
        sentences.append(
            f"Test {test_number}. "
            f"Listening {_spoken_band(row.get('listening'))}. "
            f"Reading {_spoken_band(row.get('reading'))}. "
            f"Writing {_spoken_band(row.get('writing'))}. "
            f"Speaking {_spoken_band(row.get('speaking'))}. "
            f"Overall {_spoken_band(row.get('overall'))}."
        )
    return " ".join(sentences)


def _relative_link(target: Path | None, workbook_path: Path) -> str | None:
    if target is None or not target.exists():
        return None
    try:
        return Path(os.path.relpath(target.resolve(), workbook_path.parent.resolve())).as_posix()
    except (OSError, ValueError):
        return target.resolve().as_uri()


def create_overall_summary_workbook(
    rows: Iterable[dict[str, Any]],
    output_path: Path,
    *,
    audio_path: Path | None = None,
) -> Path:
    """Create the live Excel summary used by the desktop UI.

    ``rows`` is intentionally UI-agnostic so tests and future books can reuse the
    writer. Word-derived Writing and Speaking values should already be present.
    """
    from openpyxl import Workbook
    from openpyxl.formatting.rule import CellIsRule, FormulaRule
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    audio_path = Path(audio_path) if audio_path is not None else output_path.with_name(SUMMARY_AUDIO_FILENAME)
    row_data = [dict(row) for row in rows]
    narration = build_spoken_summary(row_data)

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Overall Summary"
    sheet.sheet_view.showGridLines = False
    sheet.freeze_panes = "A5"
    sheet.auto_filter.ref = f"A4:J{4 + max(len(row_data), 1)}"

    navy = "142B4A"
    blue = "2563EB"
    pale_blue = "EAF2FF"
    pale_green = "EAF8F0"
    pale_amber = "FFF7E6"
    border_colour = "D8E2EB"
    text_colour = "172033"
    muted = "62748A"
    white = "FFFFFF"
    link_colour = "0563C1"
    thin = Side(style="thin", color=border_colour)

    sheet.merge_cells("A1:J1")
    sheet["A1"] = "IELTS Cambridge 16 — Overall Summary"
    sheet["A1"].fill = PatternFill("solid", fgColor=navy)
    sheet["A1"].font = Font(name="Aptos Display", size=20, bold=True, color=white)
    sheet["A1"].alignment = Alignment(vertical="center")
    sheet.row_dimensions[1].height = 36

    sheet.merge_cells("A2:J2")
    sheet["A2"] = "Writing and Speaking bands are read from their Word reports. Listening and Reading use saved test results."
    sheet["A2"].fill = PatternFill("solid", fgColor=pale_blue)
    sheet["A2"].font = Font(name="Aptos", size=10, color=muted)
    sheet["A2"].alignment = Alignment(vertical="center")
    sheet.row_dimensions[2].height = 27

    headers = (
        "Test",
        "Listening",
        "Reading",
        "Writing",
        "Speaking",
        "Overall Band",
        "Status",
        "Writing Report",
        "Speaking Report",
        "Overall TTS",
    )
    for column, header in enumerate(headers, 1):
        cell = sheet.cell(row=4, column=column, value=header)
        cell.fill = PatternFill("solid", fgColor=blue)
        cell.font = Font(name="Aptos", size=10, bold=True, color=white)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = Border(top=thin, bottom=thin, left=thin, right=thin)
    sheet.row_dimensions[4].height = 32

    for offset, row in enumerate(row_data, 5):
        sheet.cell(offset, 1, f"Test {int(row.get('test_number', offset - 4))}")
        for column, key in enumerate(("listening", "reading", "writing", "speaking"), 2):
            band = _band_value(row.get(key))
            sheet.cell(offset, column, band)
        sheet.cell(offset, 6, f'=IF(COUNT(B{offset}:E{offset})=4,ROUND(AVERAGE(B{offset}:E{offset})*2,0)/2,"")')
        sheet.cell(offset, 7, f'=IF(COUNTA(B{offset}:E{offset})=0,"Not started",IF(COUNT(B{offset}:E{offset})=4,"Complete","In progress"))')

        for column, key, label in (
            (8, "writing_report", "Open Writing Word"),
            (9, "speaking_report", "Open Speaking Word"),
        ):
            raw_path = row.get(key)
            target = Path(raw_path) if raw_path else None
            link = _relative_link(target, output_path)
            cell = sheet.cell(offset, column, label if link else "Not available")
            if link:
                cell.hyperlink = link
                cell.font = Font(name="Aptos", size=10, color=link_colour, underline="single")

        audio_link = _relative_link(audio_path, output_path)
        audio_cell = sheet.cell(offset, 10, "Play summary" if audio_link else "Generate from app")
        if audio_link:
            audio_cell.hyperlink = audio_link
            audio_cell.font = Font(name="Aptos", size=10, color=link_colour, underline="single")

        fill = PatternFill("solid", fgColor="FFFFFF" if offset % 2 else "F7FAFC")
        for column in range(1, 11):
            cell = sheet.cell(offset, column)
            if cell.fill.fill_type is None:
                cell.fill = fill
            if cell.font == Font():
                cell.font = Font(name="Aptos", size=10, color=text_colour)
            cell.border = Border(top=thin, bottom=thin, left=thin, right=thin)
            cell.alignment = Alignment(
                horizontal="center" if column <= 7 else "left",
                vertical="center",
                wrap_text=True,
            )
        for column in range(2, 7):
            sheet.cell(offset, column).number_format = "0.0"
        sheet.row_dimensions[offset].height = 30

    first_data_row = 5
    last_data_row = max(4 + len(row_data), first_data_row)
    status_range = f"G{first_data_row}:G{last_data_row}"
    sheet.conditional_formatting.add(
        status_range,
        FormulaRule(formula=[f'$G{first_data_row}="Complete"'], fill=PatternFill("solid", fgColor=pale_green)),
    )
    sheet.conditional_formatting.add(
        status_range,
        FormulaRule(formula=[f'$G{first_data_row}="In progress"'], fill=PatternFill("solid", fgColor=pale_amber)),
    )
    sheet.conditional_formatting.add(
        f"B{first_data_row}:F{last_data_row}",
        CellIsRule(operator="greaterThanOrEqual", formula=["7"], fill=PatternFill("solid", fgColor=pale_green)),
    )

    narration_row = last_data_row + 3
    sheet.merge_cells(start_row=narration_row, start_column=1, end_row=narration_row, end_column=10)
    title_cell = sheet.cell(narration_row, 1, "Spoken summary (TTS script)")
    title_cell.fill = PatternFill("solid", fgColor=navy)
    title_cell.font = Font(name="Aptos", size=11, bold=True, color=white)
    title_cell.alignment = Alignment(vertical="center")

    sheet.merge_cells(start_row=narration_row + 1, start_column=1, end_row=narration_row + 2, end_column=9)
    script_cell = sheet.cell(narration_row + 1, 1, narration)
    script_cell.fill = PatternFill("solid", fgColor=pale_blue)
    script_cell.font = Font(name="Aptos", size=10, color=text_colour)
    script_cell.alignment = Alignment(vertical="top", wrap_text=True)
    script_cell.border = Border(top=thin, bottom=thin, left=thin, right=thin)

    tts_link = _relative_link(audio_path, output_path)
    tts_cell = sheet.cell(narration_row + 1, 10, "Play Overall Summary.wav" if tts_link else "Generate TTS in the desktop app")
    if tts_link:
        tts_cell.hyperlink = tts_link
        tts_cell.font = Font(name="Aptos", size=10, bold=True, color=link_colour, underline="single")
    else:
        tts_cell.font = Font(name="Aptos", size=10, bold=True, color=muted)
    tts_cell.fill = PatternFill("solid", fgColor=pale_blue)
    tts_cell.alignment = Alignment(vertical="center", horizontal="center", wrap_text=True)
    tts_cell.border = Border(top=thin, bottom=thin, left=thin, right=thin)
    sheet.merge_cells(start_row=narration_row + 1, start_column=10, end_row=narration_row + 2, end_column=10)
    sheet.row_dimensions[narration_row + 1].height = 42
    sheet.row_dimensions[narration_row + 2].height = 42

    widths = (12, 13, 13, 13, 13, 15, 15, 22, 22, 22)
    for column, width in enumerate(widths, 1):
        sheet.column_dimensions[get_column_letter(column)].width = width

    workbook.calculation.fullCalcOnLoad = True
    workbook.calculation.forceFullCalc = True
    workbook.calculation.calcMode = "auto"
    workbook.properties.title = "IELTS Cambridge 16 Overall Summary"
    workbook.properties.subject = "Word-derived Writing and Speaking results with TTS"
    workbook.properties.creator = "IELTS Cambridge 16 Desktop"
    workbook.save(output_path)
    return output_path


def generate_overall_summary_tts(text: str, output_path: Path) -> Path:
    """Generate the sidecar WAV. Call from a worker thread in graphical apps."""
    import pyttsx3

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = output_path.with_name(f".{output_path.stem}.writing{output_path.suffix}")
    if temporary_path.exists():
        temporary_path.unlink()

    engine = pyttsx3.init()
    try:
        engine.setProperty("rate", 165)
        engine.save_to_file(text, str(temporary_path))
        engine.runAndWait()
    finally:
        engine.stop()

    if not temporary_path.exists() or temporary_path.stat().st_size <= 44:
        raise RuntimeError("The text-to-speech engine did not create a usable WAV file.")
    temporary_path.replace(output_path)
    return output_path
