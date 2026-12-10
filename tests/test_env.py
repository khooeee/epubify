"""Focused checks for lib/env.py."""
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "lib"))

from env import read_env  # noqa: E402


class EnvTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = pathlib.Path(tmp.name) / ".env"

    def test_reads_values_and_skips_the_rest(self):
        self.path.write_text("# A=1\n\nB=two\n C = 'x=y' \nnoise\nD=\n")
        self.assertEqual(read_env(self.path),
                         {"B": "two", "C": "x=y", "D": ""})

    def test_missing_file_is_empty(self):
        self.assertEqual(read_env(self.path), {})


if __name__ == "__main__":
    unittest.main()
