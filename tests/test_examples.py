import json
from pathlib import Path
import subprocess
import sys
import unittest

from checker import check

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "library": ["SUPPORTED", "PARTIAL", "UNSUPPORTED"],
    "garden": ["CONTRADICTED", "CONTRADICTED", "UNSUPPORTED"],
    "museum": ["SUPPORTED", "SUPPORTED", "SUPPORTED", "UNSUPPORTED"],
}


class ExampleTests(unittest.TestCase):
    def test_refunds_observed_verdicts(self):
        folder = ROOT / "examples" / "refunds"
        results = check((folder / "reference.txt").read_text(encoding="utf-8"),
                        (folder / "answer.txt").read_text(encoding="utf-8"))
        # Observed baseline, including the incorrect warranty contradiction.
        self.assertEqual([r["verdict"] for r in results],
                         ["SUPPORTED", "SUPPORTED", "CONTRADICTED",
                          "CONTRADICTED", "CONTRADICTED", "CONTRADICTED"])

    def test_examples(self):
        for name, expected in EXPECTED.items():
            with self.subTest(name=name):
                folder = ROOT / "examples" / name
                reference = (folder / "reference.txt").read_text(encoding="utf-8")
                answer = (folder / "answer.txt").read_text(encoding="utf-8")
                results = check(reference, answer)
                self.assertEqual([r["verdict"] for r in results], expected)
                for result in results:
                    self.assertTrue(result["explanation"])
                    self.assertTrue(0 <= result["coverage"] <= 1)
                    self.assertTrue(all(s in reference for s in result["evidence"]))
                output = subprocess.check_output(
                    [sys.executable, str(ROOT / "cli.py"),
                     str(folder / "reference.txt"), str(folder / "answer.txt")],
                    text=True,
                )
                self.assertEqual(json.loads(output), results)


if __name__ == "__main__":
    unittest.main()
