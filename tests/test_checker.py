import unittest

from checker import check, coverage


class CheckerTests(unittest.TestCase):
    def verdict(self, reference, claim):
        results = check(reference, claim)
        self.assertEqual(len(results), 1)
        return results[0]

    def test_direct_support_and_original_evidence(self):
        reference = "The library opened in 2018."
        result = self.verdict(reference, reference)
        self.assertEqual(result["verdict"], "SUPPORTED")
        self.assertEqual(result["evidence"], [reference])
        self.assertTrue(result["explanation"])
        self.assertGreaterEqual(result["coverage"], 0)
        self.assertLessEqual(result["coverage"], 1)

    def test_numeric_contradiction(self):
        result = self.verdict("The library opened in 2018.", "The library opened in 2019.")
        self.assertEqual(result["verdict"], "CONTRADICTED")

    def test_negation_contradiction(self):
        result = self.verdict("The garden is open.", "The garden is not open.")
        self.assertEqual(result["verdict"], "CONTRADICTED")

    def test_partial_requires_verified_component(self):
        result = self.verdict("The library has 12 study rooms.",
                              "The library has 12 study rooms and a café.")
        self.assertEqual(result["verdict"], "PARTIAL")
        self.assertIn("The library has 12 study rooms.", result["evidence"])
        self.assertEqual(result["unverified"], ["a café"])
        self.assertIn("a café", result["explanation"])

    def test_topical_similarity_is_not_partial(self):
        result = self.verdict("The library opened in 2018.", "The library employs 50 people.")
        self.assertEqual(result["verdict"], "UNSUPPORTED")
        self.assertIn("insufficient", result["explanation"].lower())

    def test_absent_evidence_distinguished(self):
        result = self.verdict("The library opened in 2018.", "Volcanoes erupt frequently.")
        self.assertEqual(result["verdict"], "UNSUPPORTED")
        self.assertEqual(result["evidence"], [])
        self.assertIn("no relevant", result["explanation"].lower())

    def test_topic_only_overlap_returns_no_evidence(self):
        reference = ("The library opened in 2018. The library has 12 study rooms. "
                     "The library is free.")
        result = self.verdict(reference, "The library employs 50 people.")
        self.assertEqual(result["evidence"], [])
        self.assertIn("employs, 50, people", result["explanation"])

    def test_different_properties_do_not_contradict(self):
        result = self.verdict("The library opened in 2018.", "The library expanded in 2022.")
        self.assertEqual(result["verdict"], "UNSUPPORTED")

    def test_different_subjects_do_not_contradict(self):
        result = self.verdict("The library opened in 2018.", "The museum opened in 2019.")
        self.assertEqual(result["verdict"], "UNSUPPORTED")

    def test_different_context_does_not_contradict(self):
        result = self.verdict("The library has 12 rooms in 2018.",
                              "The library has 15 rooms in 2022.")
        self.assertEqual(result["verdict"], "UNSUPPORTED")

    def test_negation_with_different_context(self):
        result = self.verdict("The garden is open in summer.",
                              "The garden is not open in winter.")
        self.assertEqual(result["verdict"], "UNSUPPORTED")

    def test_overlap_is_not_proof(self):
        reference = "The museum employs the library."
        claim = "The library employs the museum."
        result = self.verdict(reference, claim)
        self.assertEqual(coverage(claim, [reference]), 1)
        self.assertEqual(result["coverage"], 0)
        self.assertEqual(result["verdict"], "UNSUPPORTED")

    def test_signed_values_are_not_identical(self):
        result = self.verdict("The tank is -5 degrees.", "The tank is 5 degrees.")
        self.assertNotEqual(result["verdict"], "SUPPORTED")

    def test_bounds_are_not_exact_counts(self):
        result = self.verdict("The library has 12 rooms or more.",
                              "The library has 15 rooms or more.")
        self.assertEqual(result["verdict"], "UNSUPPORTED")

    def test_shared_subject_clauses(self):
        results = check("The museum opened in 2015. The museum closed in 2021.",
                        "The museum opened in 2015 and closed in 2021.")
        self.assertEqual([r["verdict"] for r in results], ["SUPPORTED", "SUPPORTED"])

    def test_shared_subject_preserves_original_case(self):
        results = check("NASA opened in 2015. NASA closed in 2021.",
                        "NASA opened in 2015 and closed in 2021.")
        self.assertEqual(results[1]["claim"], "NASA closed in 2021.")

    def test_sentence_extraction_and_determinism(self):
        reference = "The garden opened in 2020. The garden is free."
        answer = "The garden opened in 2020. The garden is free."
        results = check(reference, answer)
        self.assertEqual([r["verdict"] for r in results], ["SUPPORTED", "SUPPORTED"])
        self.assertEqual(results, check(reference, answer))
        self.assertEqual(check(reference, "  "), [])

    def test_empty_reference(self):
        result = self.verdict("", "The garden is free.")
        self.assertEqual(result["verdict"], "UNSUPPORTED")
        self.assertEqual(result["evidence"], [])


if __name__ == "__main__":
    unittest.main()
