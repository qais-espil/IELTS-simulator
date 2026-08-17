from __future__ import annotations

import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from openpyxl import load_workbook

from overall_summary_report import (
    SUMMARY_AUDIO_FILENAME,
    build_spoken_summary,
    create_overall_summary_workbook,
    generate_overall_summary_tts,
)


class OverallSummaryReportTests(unittest.TestCase):
    def test_workbook_contains_formulas_word_links_and_tts_script(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            writing_report = root / "test1" / "writing" / "latest_task2_detailed_report.docx"
            speaking_report = root / "test1" / "speaking" / "IELTS_Speaking_Feedback.docx"
            writing_report.parent.mkdir(parents=True)
            speaking_report.parent.mkdir(parents=True)
            writing_report.write_bytes(b"word")
            speaking_report.write_bytes(b"word")
            audio_path = root / SUMMARY_AUDIO_FILENAME
            audio_path.write_bytes(b"RIFF-test")
            rows = [
                {
                    "test_number": 1,
                    "listening": 7.0,
                    "reading": 6.5,
                    "writing": 6.5,
                    "speaking": 7.0,
                    "overall": 7.0,
                    "writing_report": writing_report,
                    "speaking_report": speaking_report,
                }
            ]
            output = create_overall_summary_workbook(
                rows,
                root / "Overall Summary.xlsx",
                audio_path=audio_path,
            )

            workbook = load_workbook(output, data_only=False)
            sheet = workbook["Overall Summary"]

            self.assertEqual(sheet["A1"].value, "IELTS Cambridge 16 — Overall Summary")
            self.assertEqual(sheet["A5"].value, "Test 1")
            self.assertEqual(sheet["B5"].value, 7.0)
            self.assertEqual(sheet["E5"].value, 7.0)
            self.assertEqual(
                sheet["F5"].value,
                '=IF(COUNT(B5:E5)=4,ROUND(AVERAGE(B5:E5)*2,0)/2,"")',
            )
            self.assertIn("latest_task2_detailed_report.docx", sheet["H5"].hyperlink.target)
            self.assertIn("IELTS_Speaking_Feedback.docx", sheet["I5"].hyperlink.target)
            self.assertEqual(sheet["J5"].hyperlink.target, SUMMARY_AUDIO_FILENAME)
            narration = " ".join(
                str(sheet.cell(row=row, column=1).value or "")
                for row in range(1, sheet.max_row + 1)
            )
            self.assertIn("Test 1. Listening band 7", narration)

    def test_spoken_summary_marks_missing_bands(self):
        text = build_spoken_summary(
            [{"test_number": 2, "listening": 6.0, "reading": None, "writing": None, "speaking": 5.5, "overall": None}]
        )
        self.assertIn("Test 2", text)
        self.assertIn("Reading not available", text)
        self.assertIn("Speaking band 5.5", text)

    def test_tts_writer_uses_atomic_sidecar_file(self):
        class FakeEngine:
            def setProperty(self, *_args):
                return None

            def save_to_file(self, _text, filename):
                Path(filename).write_bytes(b"RIFF" + b"0" * 100)

            def runAndWait(self):
                return None

            def stop(self):
                return None

        fake_module = types.SimpleNamespace(init=lambda: FakeEngine())
        with tempfile.TemporaryDirectory() as tmpdir:
            output = Path(tmpdir) / SUMMARY_AUDIO_FILENAME
            with patch.dict(sys.modules, {"pyttsx3": fake_module}):
                generated = generate_overall_summary_tts("A short summary.", output)

            self.assertEqual(generated, output)
            self.assertTrue(output.is_file())
            self.assertFalse(output.with_name(".Overall Summary.writing.wav").exists())


if __name__ == "__main__":
    unittest.main()
