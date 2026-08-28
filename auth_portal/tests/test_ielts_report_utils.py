from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from docx import Document

from ielts_report_utils import (
    SPEAKING_AUDIO_FILENAME,
    SPEAKING_BUNDLE_FILENAME,
    SPEAKING_RESULT_FILENAME,
    SPEAKING_WORD_FILENAME,
    discover_speaking_artifacts,
    load_speaking_result,
    load_speaking_word_result,
    load_writing_result,
    load_writing_task1_word_result,
    load_writing_task2_word_result,
    round_to_half,
    round_to_whole,
    weighted_writing_band,
)


def _write_speaking_docx(
    path: Path,
    *,
    overall: float = 6.5,
    fluency: float = 6.0,
    lexical: float = 6.5,
    grammar: float = 7.0,
    pronunciation: float = 6.0,
    summary: str = "A Word-authoritative speaking summary.",
) -> None:
    document = Document()
    document.add_paragraph("IELTS Speaking Feedback Report")
    document.add_paragraph("Cambridge Speaking Test 1")
    table = document.add_table(rows=2, cols=5)
    headers = (
        "Overall",
        "Fluency & Coherence",
        "Lexical Resource",
        "Grammar",
        "Pronunciation",
    )
    values = (overall, fluency, lexical, grammar, pronunciation)
    for index, value in enumerate(headers):
        table.cell(0, index).text = str(value)
    for index, value in enumerate(values):
        table.cell(1, index).text = str(value)
    document.add_paragraph("Overall Summary")
    document.add_paragraph(summary)
    document.add_paragraph("Strengths")
    document.add_paragraph("A retained strength.", style="List Bullet")
    document.save(path)


def _write_complete_speaking_run(
    run_dir: Path,
    *,
    json_payload: dict | None = None,
    make_word: bool = True,
    make_audio: bool = True,
    make_bundle: bool = True,
) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    if make_word:
        _write_speaking_docx(run_dir / SPEAKING_WORD_FILENAME)
    (run_dir / SPEAKING_RESULT_FILENAME).write_text(
        json.dumps(json_payload if json_payload is not None else {"ok": True}),
        encoding="utf-8",
    )
    if make_audio:
        (run_dir / SPEAKING_AUDIO_FILENAME).write_bytes(b"RIFF-test-audio")
    if make_bundle:
        (run_dir / SPEAKING_BUNDLE_FILENAME).write_bytes(b"PK-test-bundle")


def _write_task1_docx(path: Path, band: float) -> None:
    document = Document()
    document.add_heading("Modal Scores", level=1)
    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Criterion"
    table.cell(0, 1).text = "Modal score"
    for label, value in (
        ("Task Response", 6),
        ("Coherence and Cohesion", 6.5),
        ("Lexical Resource", 6),
        ("Grammatical Range and Accuracy", 6),
        ("Final Band", band),
    ):
        cells = table.add_row().cells
        cells[0].text = str(label)
        cells[1].text = str(value)
    document.save(path)


def _write_task2_docx(path: Path, band: float) -> None:
    document = Document()
    document.add_heading("Authoritative Stage 1 Evaluation", level=1)
    document.add_paragraph(
        "Task Response Score: 7\n"
        "Coherence and Cohesion Score: 7\n"
        "Lexical Resource Score: 7\n"
        "Grammatical Range and Accuracy Score: 7\n"
        f"Final Band Score: {band}"
    )
    document.save(path)


class IeltsReportUtilsTests(unittest.TestCase):
    def test_speaking_word_result_reads_bands_and_summary(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / SPEAKING_WORD_FILENAME
            _write_speaking_docx(path)

            result = load_speaking_word_result(path)

        self.assertEqual(result["band"], 6.5)
        self.assertEqual(result["overall_band"], 6.5)
        self.assertEqual(result["bands"]["fluency_coherence"]["band"], 6.0)
        self.assertEqual(result["bands"]["lexical_resource"]["band"], 6.5)
        self.assertEqual(result["bands"]["grammar"]["band"], 7.0)
        self.assertEqual(result["bands"]["pronunciation"]["band"], 6.0)
        self.assertEqual(result["summary"], "A Word-authoritative speaking summary.")
        self.assertEqual(result["test_number"], 1)

    def test_discovery_uses_timestamp_and_skips_newer_incomplete_run(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            answers_root = Path(tmpdir)
            test_root = answers_root / "test1"
            complete = test_root / "speaking_test_1_20260816_190000"
            incomplete = test_root / "speaking_test_1_20260816_200000"
            _write_complete_speaking_run(complete)
            _write_complete_speaking_run(incomplete, make_bundle=False)

            artifacts = discover_speaking_artifacts(answers_root, 1)

        self.assertIsNotNone(artifacts)
        assert artifacts is not None
        self.assertEqual(artifacts["output_folder"].name, complete.name)
        self.assertEqual(artifacts["word_report"].name, SPEAKING_WORD_FILENAME)
        self.assertEqual(artifacts["result_json"].parent, artifacts["output_folder"])
        self.assertEqual(artifacts["final_audio"].parent, artifacts["output_folder"])
        self.assertEqual(artifacts["server_bundle"].parent, artifacts["output_folder"])

    def test_speaking_json_detail_is_retained_but_word_values_and_paths_win(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            test_root = Path(tmpdir) / "test1"
            run_dir = test_root / "speaking_test_1_20260816_210000"
            json_payload = {
                "ok": True,
                "overall_band": 9,
                "overall_long_report": "Stale JSON summary.",
                "answers": [{"answer_index": 0, "transcript": "Retained detail"}],
                "bands": {
                    "fluency_coherence": {
                        "band": 9,
                        "evidence": ["Retained JSON evidence"],
                    },
                    "lexical_resource": {"band": 9},
                    "grammar": {"band": 9},
                    "pronunciation": {"band": 9},
                },
                "final_audio_path": "C:/stale/location/final_feedback.wav",
            }
            _write_complete_speaking_run(run_dir, json_payload=json_payload)

            loaded = load_speaking_result(test_root, 1)

        self.assertIsNotNone(loaded)
        assert loaded is not None
        result, artifacts = loaded
        self.assertEqual(result["overall_band"], 6.5)
        self.assertEqual(result["overall_long_report"], "A Word-authoritative speaking summary.")
        self.assertEqual(result["bands"]["fluency_coherence"]["band"], 6.0)
        self.assertEqual(
            result["bands"]["fluency_coherence"]["evidence"],
            ["Retained JSON evidence"],
        )
        self.assertEqual(result["answers"][0]["transcript"], "Retained detail")
        self.assertEqual(Path(result["final_audio_path"]), artifacts["final_audio"])
        self.assertEqual(Path(result["word_report_path"]), artifacts["word_report"])

    def test_task_word_parsers_read_authoritative_band_values(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            task1 = root / "task1.docx"
            task2 = root / "task2.docx"
            _write_task1_docx(task1, 6.0)
            _write_task2_docx(task2, 7.0)

            task1_result = load_writing_task1_word_result(task1)
            task2_result = load_writing_task2_word_result(task2)

        self.assertEqual(task1_result["band"], 6.0)
        self.assertEqual(task2_result["band"], 7.0)

    def test_writing_result_merges_json_and_uses_word_bands_for_weighting(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            writing_root = Path(tmpdir)
            output = writing_root / "writing_outputs"
            output.mkdir()
            _write_task1_docx(output / "latest_task1_detailed_report.docx", 6.0)
            _write_task2_docx(output / "latest_task2_detailed_report.docx", 7.0)
            (output / "latest_task1_detailed_report.json").write_text(
                json.dumps({"final_band_score": 9, "task1_detail": "retained"}),
                encoding="utf-8",
            )
            (output / "latest_task2_detailed_report.json").write_text(
                json.dumps({"final_band_score": 3, "task2_detail": "retained"}),
                encoding="utf-8",
            )

            result = load_writing_result(writing_root)

        self.assertEqual(result["task1_band"], 6.0)
        self.assertEqual(result["task2_band"], 7.0)
        self.assertEqual(result["task1"]["final_band_score"], 6.0)
        self.assertEqual(result["task2"]["final_band_score"], 7.0)
        self.assertEqual(result["task1"]["task1_detail"], "retained")
        self.assertEqual(result["task2"]["task2_detail"], "retained")
        self.assertAlmostEqual(result["weighted_score"], 20 / 3)
        self.assertEqual(result["band"], 6.5)
        self.assertEqual(result["reports"]["task1_word"].parent.name, "writing_outputs")

    def test_round_to_half_and_weighted_writing_band_use_half_up_rounding(self):
        self.assertEqual(round_to_half(6.24), 6.0)
        self.assertEqual(round_to_half(6.25), 6.5)
        self.assertEqual(round_to_half(6.74), 6.5)
        self.assertEqual(round_to_half(6.75), 7.0)
        self.assertEqual(weighted_writing_band(6.0, 7.0), 6.5)

    def test_individual_writing_task_bands_round_to_whole_numbers(self):
        self.assertEqual(round_to_whole(5.4), 5)
        self.assertEqual(round_to_whole(5.5), 6)
        self.assertEqual(round_to_whole(6.5), 7)


if __name__ == "__main__":
    unittest.main()
