import tempfile
import unittest
from pathlib import Path

from speaking.speaking_feedback_table import build_feedback_rows, save_feedback_reports


class SpeakingFeedbackTableTests(unittest.TestCase):
    def test_rows_keep_local_audio_and_structured_feedback(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            folder = Path(tmpdir)
            answers = [
                {
                    "answer_index": 0,
                    "question": "Where do you live?",
                    "transcript": "I live in Damascus.",
                    "feedback": {
                        "short_feedback": "Clear answer.",
                        "proofread_version": "I live in Damascus.",
                        "grammar": "Accurate.",
                    },
                }
            ]
            short_rows, long_rows = build_feedback_rows(answers, folder)

        self.assertEqual(short_rows[0]["voice record"], str(folder / "answer_0.wav"))
        self.assertEqual(short_rows[0]["feedback"], "Clear answer.")
        self.assertEqual(long_rows[0]["grammar"], "Accurate.")

    def test_saved_report_uses_current_feedback_2_filenames(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reports = save_feedback_reports(
                tmpdir,
                [{"answer_index": 0, "question": "Question", "feedback": {}}],
                "Overall summary",
            )

            self.assertEqual(Path(reports["feedback_csv"]).name, "feedback_2_table.csv")
            self.assertEqual(Path(reports["feedback_long_csv"]).name, "feedback_2_table_long.csv")
            self.assertTrue(Path(reports["feedback_txt"]).is_file())


if __name__ == "__main__":
    unittest.main()
