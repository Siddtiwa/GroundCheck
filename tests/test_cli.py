from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "cli.py"), *map(str, args)],
                              capture_output=True, text=True)

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as folder:
            result = self.run_cli(Path(folder) / "missing", Path(folder) / "answer")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(len(result.stderr.splitlines()), 1)
        self.assertEqual(result.stdout, "")

    def test_invalid_utf8(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input"
            path.write_bytes(bytes([255]))
            result = self.run_cli(path, path)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(len(result.stderr.splitlines()), 1)

    def test_strict_exit_status(self):
        folder = ROOT / "examples" / "library"
        args = (folder / "reference.txt", folder / "answer.txt")
        self.assertEqual(self.run_cli(*args).returncode, 0)
        self.assertEqual(self.run_cli("--strict", *args).returncode, 1)
        self.assertEqual(self.run_cli("--strict", args[0], args[0]).returncode, 0)
