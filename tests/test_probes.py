from pathlib import Path
import unittest

from checker import check

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
LIBRARY = (EXAMPLES / "library" / "reference.txt").read_text(encoding="utf-8")
REFUNDS = (EXAMPLES / "refunds" / "reference.txt").read_text(encoding="utf-8")


class ProbeTests(unittest.TestCase):
    def verdict(self, reference, claim):
        return check(reference, claim)[0]["verdict"]

    def test_120_rooms(self):
        self.assertNotEqual(self.verdict(LIBRARY, "The library has 120 study rooms."), "SUPPORTED")

    def test_twelve_rooms(self):
        self.assertEqual(self.verdict(LIBRARY, "The library has twelve study rooms."), "SUPPORTED")

    def test_not_free(self):
        self.assertEqual(self.verdict(LIBRARY, "The library is not free."), "CONTRADICTED")

    def test_opening_year(self):
        self.assertEqual(self.verdict(LIBRARY, "The library opened in 2019."), "CONTRADICTED")

    def test_empty_answer(self):
        self.assertEqual(check(LIBRARY, ""), [])

    def test_empty_reference(self):
        results = check("", "The library is free. The library opened in 2018.")
        self.assertEqual([r["verdict"] for r in results], ["UNSUPPORTED", "UNSUPPORTED"])

    @unittest.expectedFailure
    def test_money_back_paraphrase(self):
        self.assertEqual(self.verdict(REFUNDS, "You'll get your money back if you send something back within a month."),
                         "SUPPORTED")

    @unittest.expectedFailure
    def test_shipping_always_free(self):
        self.assertEqual(self.verdict(REFUNDS, "Return shipping is always free."), "CONTRADICTED")
