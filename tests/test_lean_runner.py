"""The Lean runner keeps accepted commands and reports only fresh results."""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "lib"))

from runners import lean  # noqa: E402


def message(line, text, error=False, kind=""):
    return json.dumps(dict(pos=dict(line=line), data=text, isSilent=False,
                           severity="error" if error else "information", kind=kind))


class LeanRunnerTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.listing = self.root / "Book.lean"
        lean.reset(self.root, None)

    def run_block(self, code, *diagnostics, status=0):
        result = subprocess.CompletedProcess([], status, "\n".join(diagnostics), "")
        with mock.patch.object(subprocess, "run", return_value=result) as run:
            value = lean.run(code)
            self.assertIn("-DwarningAsError=true", run.call_args.args[0])
            self.assertTrue(run.call_args.kwargs["input"].endswith(code + "\n\n"))
            return value

    def test_output_after_resume(self):
        first = message(1, "5")
        self.assertEqual(self.run_block("#eval 5", first), (True, "5"))
        lean.resume(self.root, None)
        result = self.run_block("#eval 6", first, message(3, "6"))
        self.assertEqual(result, (True, "6"))
        self.assertEqual(self.listing.read_text(), "#eval 5\n\n#eval 6\n\n")
        lean.reset(self.root, None)
        self.assertEqual(self.listing.read_text(), "")

    def test_failed_example_does_not_poison_the_next(self):
        self.run_block("def x := 5")
        error = message(3, "bad proof", True)
        self.assertEqual(self.run_block("example : x = 2 := by rfl", error, status=1),
                         (False, "bad proof"))
        self.assertEqual(self.listing.read_text(), "def x := 5\n\n")

    def test_holes_and_process_failures_cannot_count_as_expected_errors(self):
        with self.assertRaisesRegex(SystemExit, "unfinished"):
            self.run_block("example : True := by sorry",
                           message(1, "hole", True, "hasSorry"), status=1)
        with self.assertRaisesRegex(SystemExit, "runner failed"):
            self.run_block("example : True := by trivial", status=1)
