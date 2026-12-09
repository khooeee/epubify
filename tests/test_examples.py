"""Focused checks for how lib/examples.py renders fenced blocks."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "lib"))

from examples import FENCE, _render  # noqa: E402


class FakeRunner:
    LANGUAGE = "sql"

    def __init__(self, output):
        self.output = output
        self.ran = []

    def run(self, code):
        self.ran.append(code)
        return True, self.output


def render(text, runner, max_lines=10):
    return FENCE.sub(lambda m: _render(m, runner, "x.md", max_lines), text)


class RenderTest(unittest.TestCase):
    def test_output_inserted_and_cut(self):
        runner = FakeRunner("\n".join(str(i) for i in range(12)))
        out = render("```sql\nSELECT 1\n```\n", runner)
        self.assertIn("```text\n0\n", out)
        self.assertIn("\n9\n...\n```", out)
        self.assertNotIn("\n10\n", out)

    def test_hide_runs_but_prints_nothing(self):
        runner = FakeRunner("1")
        out = render("a\n```{.sql .hide}\nCREATE x\n```\nb\n", runner)
        self.assertEqual(out, "a\nb\n")
        self.assertEqual(runner.ran, ["CREATE x\n"])

    def test_hide_without_runner(self):
        out = render("```{.sql .hide}\nCREATE x\n```\n", None)
        self.assertEqual(out, "")

    def test_quiet_keeps_code_drops_output(self):
        runner = FakeRunner("1")
        text = "```{.sql .quiet}\nSELECT 1\n```\n"
        self.assertEqual(render(text, runner), text)


if __name__ == "__main__":
    unittest.main()
