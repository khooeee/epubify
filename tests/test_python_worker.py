"""Focused checks for lib/runners/python_worker.py."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent
                       / "lib" / "runners"))

from python_worker import run  # noqa: E402


class WorkerTest(unittest.TestCase):
    def test_prints_and_last_expression(self):
        self.assertEqual(run("print('hi')\n1 + 1", {}), (True, "hi\n2", None))

    def test_none_and_statements_print_nothing(self):
        self.assertEqual(run("x = 1", {}), (True, "", None))
        self.assertEqual(run("None", {}), (True, "", None))

    def test_shared_namespace(self):
        names = {}
        run("x = 41", names)
        self.assertEqual(run("x + 1", names), (True, "42", None))

    def test_errors_are_one_line(self):
        self.assertEqual(run("1 / 0", {}),
                         (False, "ZeroDivisionError: division by zero", 1))
        ok, out, line = run("x = 1\n1 / 0", {})
        self.assertFalse(ok)
        self.assertEqual(out, "ZeroDivisionError: division by zero")
        self.assertEqual(line, 2)
        ok, out, line = run("def", {})
        self.assertFalse(ok)
        self.assertTrue(out.startswith("SyntaxError"))
        self.assertEqual(line, 1)


if __name__ == "__main__":
    unittest.main()
