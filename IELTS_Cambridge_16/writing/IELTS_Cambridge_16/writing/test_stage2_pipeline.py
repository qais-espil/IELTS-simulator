import json
import tempfile
import unittest
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

from ielts_ollama_cloud_word_report import (
    parse_modal_evaluation,
    run_stage2_pipeline,
)


MODAL_OUTPUT = """IELTS Writing Task 1 Evaluation

Task Response Score: 6.0
Task Response Feedback: The overview is present and relevant.

Coherence and Cohesion Score: 5.5
Coherence and Cohesion Feedback: Paragraphing is generally clear.

Lexical Resource Score: 5.5
Lexical Resource Feedback: There is some range, with occasional imprecision.

Grammatical Range and Accuracy Score: 5.0
Grammatical Range and Accuracy Feedback: Frequent grammatical errors remain.

Final Band Score: 5.5
"""


class FakeOllamaClient:
    def chat(self, **kwargs):
        del kwargs
        corrected = (
            "The chart shows a clear increase in the figures over the period. "
            "Malaysia records the highest proportion, while Thailand remains lower."
        )
        improved = " ".join([corrected] * 9)
        report = {
            "report_title": "IELTS Writing Task 1 Detailed Report",
            "task_type": "Academic Writing Task 1",
            "topic": "wrong topic that normalization must replace",
            "given_scores": {
                "task_response": "9.0",
                "coherence_and_cohesion": "9.0",
                "lexical_resource": "9.0",
                "grammatical_range_and_accuracy": "9.0",
            },
            "given_feedback": {
                "task_response": "wrong",
                "coherence_and_cohesion": "wrong",
                "lexical_resource": "wrong",
                "grammatical_range_and_accuracy": "wrong",
            },
            "word_count": {},
            "simple_explanation": {
                "task_response": "Add accurate key comparisons.",
                "coherence_and_cohesion": "Group similar trends.",
                "lexical_resource": "Choose more precise trend verbs.",
                "grammatical_range_and_accuracy": "Check agreement and articles.",
            },
            "corrected_essay": corrected,
            "sentence_analysis": [
                {
                    "sentence_number": 1,
                    "original_sentence": "The chart show an increase.",
                    "status": "problematic",
                    "problems": ["Subject-verb agreement."],
                    "correction": "The chart shows an increase.",
                    "why_better": "The singular subject takes 'shows'.",
                    "correction_runs": [
                        {"text": "The chart ", "type": "normal"},
                        {"text": "show", "type": "delete"},
                        {"text": "shows", "type": "insert"},
                        {"text": " an increase.", "type": "normal"},
                    ],
                }
            ],
            "mistakes_by_category": {
                "task_response": [],
                "coherence_and_cohesion": [],
                "lexical_resource": [],
                "grammatical_range_and_accuracy": [
                    {
                        "quoted_text": "chart show",
                        "problem": "Agreement error.",
                        "fix": "chart shows",
                    }
                ],
            },
            "biggest_score_reducing_mistakes": [
                {
                    "mistake": "Inaccurate grammar",
                    "why_it_hurt": "It reduces clarity.",
                }
            ],
            "improved_full_essay": improved,
            "practical_advice": ["Plan an overview before writing details."],
        }
        return {"message": {"content": json.dumps(report)}}


class Stage2PipelineTests(unittest.TestCase):
    def test_parse_modal_evaluation_extracts_authoritative_values(self):
        parsed = parse_modal_evaluation(MODAL_OUTPUT)
        self.assertEqual(parsed["task_response_score"], 6.0)
        self.assertEqual(parsed["coherence_cohesion_score"], 5.5)
        self.assertEqual(parsed["lexical_resource_score"], 5.5)
        self.assertEqual(parsed["grammar_score"], 5.0)
        self.assertEqual(parsed["final_band_score"], 5.5)
        self.assertEqual(
            parsed["grammar_feedback"],
            "Frequent grammatical errors remain.",
        )

    def test_parse_modal_evaluation_rejects_incomplete_output(self):
        with self.assertRaises(ValueError):
            parse_modal_evaluation("Task Response Score: 6.0")

    def test_pipeline_preserves_modal_and_appends_report(self):
        topic = "The chart shows urban population changes."
        essay = "The chart show an increase."
        with tempfile.TemporaryDirectory() as temporary_directory:
            combined = run_stage2_pipeline(
                modal_output=MODAL_OUTPUT,
                topic=topic,
                essay=essay,
                image_description="Four line series are shown.",
                output_dir=temporary_directory,
                client=FakeOllamaClient(),
            )

            self.assertEqual(combined["modal_evaluation"], MODAL_OUTPUT)
            self.assertEqual(combined["evaluation"]["raw_output"], MODAL_OUTPUT)
            self.assertEqual(combined["scores"]["final_band_score"], 5.5)
            self.assertEqual(
                combined["detailed_report"]["given_scores"]["task_response"],
                "6.0",
            )
            self.assertEqual(
                combined["detailed_report"]["given_feedback"]["task_response"],
                "The overview is present and relevant.",
            )
            self.assertEqual(combined["detailed_report"]["topic"], topic)

            json_path = Path(combined["report_json_path"])
            docx_path = Path(combined["report_docx_path"])
            self.assertTrue(json_path.is_file())
            self.assertTrue(docx_path.is_file())
            self.assertGreater(docx_path.stat().st_size, 0)
            saved = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["modal_evaluation"], MODAL_OUTPUT)

            document = Document(docx_path)
            document_text = "\n".join(
                paragraph.text for paragraph in document.paragraphs
            )
            self.assertIn("IELTS Writing Task 1 Detailed Report", document_text)
            self.assertIn("The overview is present and relevant.", document_text)

            section = document.sections[0]
            self.assertEqual(section.page_width, Inches(8.5))
            self.assertEqual(section.page_height, Inches(11))
            self.assertEqual(section.top_margin, Inches(1))
            self.assertEqual(section.right_margin, Inches(1))
            self.assertEqual(section.bottom_margin, Inches(1))
            self.assertEqual(section.left_margin, Inches(1))
            self.assertEqual(document.styles["Normal"].font.size, Pt(11))
            self.assertEqual(document.styles["Heading 1"].font.size, Pt(16))

            self.assertEqual(len(document.tables), 2)
            expected_widths = ([7200, 2160], [4680, 4680])
            for table, widths in zip(document.tables, expected_widths):
                table_properties = table._tbl.tblPr
                table_width = table_properties.find(qn("w:tblW"))
                table_indent = table_properties.find(qn("w:tblInd"))
                self.assertEqual(table_width.get(qn("w:w")), "9360")
                self.assertEqual(table_width.get(qn("w:type")), "dxa")
                self.assertEqual(table_indent.get(qn("w:w")), "120")
                grid_widths = [
                    int(column.get(qn("w:w")))
                    for column in table._tbl.tblGrid
                ]
                self.assertEqual(grid_widths, widths)
                for row in table.rows:
                    cell_widths = [
                        int(cell._tc.tcPr.tcW.get(qn("w:w")))
                        for cell in row.cells
                    ]
                    self.assertEqual(cell_widths, widths)


if __name__ == "__main__":
    unittest.main()
