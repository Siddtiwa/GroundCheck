import unittest

from checker import fallback, fallback_words


class FallbackTests(unittest.TestCase):
    def test_number_and_unit_normalization(self):
        self.assertEqual(fallback_words("twelve"), fallback_words("12"))
        self.assertEqual(fallback_words("$50"), fallback_words("50 dollars"))
        self.assertEqual(fallback_words("30-day"), fallback_words("30 day"))

    def test_numeric_conflict(self):
        verdict, evidence, explanation = fallback("Delivery takes 30 days.",
                                                   ["Delivery takes 60 days."])
        self.assertEqual(verdict, "CONTRADICTED")
        self.assertEqual(evidence, ["Delivery takes 60 days."])
        self.assertIn("30", explanation)
        self.assertIn("60", explanation)

    def test_missing_number(self):
        result = fallback("Delivery takes 30 days.", ["Delivery takes several days."])
        self.assertEqual(result[0], "PARTIAL")

    def test_polarity_checks_more_than_best_sentence(self):
        result = fallback("Delivery is free.", ["Delivery is free for members.",
                                                 "Delivery is not free."])
        self.assertEqual(result[0], "CONTRADICTED")
        self.assertEqual(result[1], ["Delivery is not free."])
