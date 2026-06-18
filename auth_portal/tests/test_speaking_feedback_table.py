import unittest

from speaking_feedback_table import extractOverallFeedback


class SpeakingFeedbackTableTests(unittest.TestCase):
    def test_overall_after_suggestions_is_used_for_short_table(self):
        feedback = """
Overall: This is the first content-level overall and should not be used.
Fluency & Coherence: Clear enough.
Lexical Resource: Some range.
Grammar: Some slips.
Suggestions: Practise articles and linking.
Overall: This is the final overall after suggestions and should be used.
"""
        self.assertEqual(
            extractOverallFeedback(feedback),
            "This is the final overall after suggestions and should be used.",
        )

    def test_second_overall_is_used_when_no_suggestions_label_is_between(self):
        feedback = """
Overall: First overall.
Grammar: Accurate.
Overall: Second overall.
"""
        self.assertEqual(extractOverallFeedback(feedback), "Second overall.")

    def test_single_overall_still_works(self):
        self.assertEqual(
            extractOverallFeedback("Grammar: Fine.\nOverall: Only overall."),
            "Only overall.",
        )


if __name__ == "__main__":
    unittest.main()
