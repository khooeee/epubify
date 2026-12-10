"""Focused checks for how lib/examples.py renders fenced blocks."""
import pathlib
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "lib"))

from book import Book  # noqa: E402
from examples import FENCE, _render, _render_book, _run  # noqa: E402


class FakeRunner:
    LANGUAGE = "sql"

    def __init__(self, output):
        self.output = output
        self.ran = []

    def run(self, code):
        self.ran.append(code)
        return True, self.output

    def write(self, name, text, append=False):
        self.ran.append((name, text, append))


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


class FileTest(unittest.TestCase):
    def test_file_block_writes_and_shows_path(self):
        runner = FakeRunner("")
        text = '```{.toml file="a/task.toml"}\nx = 1\n```\n'
        out = render(text, runner)
        self.assertEqual(runner.ran, [("a/task.toml", "x = 1\n", False)])
        self.assertEqual(out, "`a/task.toml`\n\n```toml\nx = 1\n```\n")

    def test_hidden_append(self):
        runner = FakeRunner("")
        text = '```{.bash .hide .append file="t.sh"}\necho\n```\n'
        self.assertEqual(render(text, runner), "")
        self.assertEqual(runner.ran, [("t.sh", "echo\n", True)])


class SnapRunner:
    LANGUAGE = "sql"
    SNAPSHOT = True
    VERSION = "1"
    last_line = None

    def __init__(self):
        self.runs = []
        self.resets = 0
        self.resumes = 0
        self.path = None

    def reset(self, path, book):
        self.resets += 1
        self.path = path
        shutil.rmtree(path, ignore_errors=True)
        path.mkdir(parents=True)

    def resume(self, path, book):
        self.resumes += 1
        self.path = path
        self.restored = (path / "n").read_text()

    def run(self, code):
        self.runs.append(code)
        (self.path / "n").write_text(str(len(self.runs)))
        return True, "ok"


class ResumeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name) / "book"
        chapters = self.root / "chapters"
        chapters.mkdir(parents=True)
        (chapters / "01-a.md").write_text("```sql\nSELECT 1\n```\n")
        (chapters / "02-b.md").write_text("```sql\nSELECT 2\n```\n")
        self.book = Book(root=self.root, title="T", version=1, author="A",
                         runner="sql")
        self.cache = pathlib.Path(tmp.name) / "cache"
        self.runner = SnapRunner()

    def test_second_build_skips_unchanged_chapters(self):
        _render_book(self.book, self.cache, self.runner)
        self.runner.runs.clear()
        _render_book(self.book, self.cache, self.runner)
        self.assertEqual(self.runner.runs, [])
        self.assertEqual(self.runner.resets, 1)
        self.assertEqual(self.runner.resumes, 0)

    def test_a_later_chapter_resumes(self):
        _render_book(self.book, self.cache, self.runner)
        chapter = self.root / "chapters" / "02-b.md"
        chapter.write_text("```sql\nSELECT 9\n```\n")
        self.runner.runs.clear()
        _render_book(self.book, self.cache, self.runner)
        self.assertEqual(self.runner.resets, 1)
        self.assertEqual(self.runner.resumes, 1)
        self.assertEqual(self.runner.runs, ["SELECT 9\n"])
        self.assertEqual(self.runner.restored, "1")

    def test_failure_names_the_line(self):
        class R:
            last_line = 6

            def run(self, code):
                return False, "nope"

        with self.assertRaises(SystemExit) as stop:
            _run(R(), "x", False, "c.md")
        self.assertIn("c.md:6", str(stop.exception))


if __name__ == "__main__":
    unittest.main()
