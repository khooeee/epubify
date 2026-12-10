"""Focused checks for lib/overlap.py. Run from the repo root:

    python3 -m unittest
"""
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "lib"))

from book import Book  # noqa: E402
from overlap import find_overlap  # noqa: E402

COPIED = "the quick brown fox jumps over the lazy dog near a river"


class OverlapTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        (self.root / "book/chapters").mkdir(parents=True)
        (self.root / "docs").mkdir()

    def compare(self, chapter, source, name="page.md"):
        (self.root / "book/chapters/01-a.md").write_text(chapter)
        (self.root / "docs" / name).write_text(source)
        book = Book(self.root / "book", title="T", version=1, author="A")
        return find_overlap(book, [self.root / "docs"])

    def test_copied_run_is_found_whole(self):
        _, runs, _ = self.compare(f"Mine, then {COPIED}, and mine.",
                                  f"Theirs: {COPIED.upper()}! Theirs.")
        self.assertEqual([r.text for r in runs], [COPIED])
        self.assertEqual(runs[0].size, 12)

    def test_separate_runs_stay_separate(self):
        other = "seven silver swans swam slowly south seeking some shade"
        _, runs, _ = self.compare(f"{COPIED} with words between {other}",
                                  f"{other} elsewhere {COPIED}")
        self.assertEqual(sorted(r.text for r in runs), sorted([COPIED, other]))

    def test_own_words_are_clean(self):
        count, runs, similar = self.compare("Something else entirely.", COPIED)
        self.assertEqual((count, runs, similar), (1, [], []))

    def test_reworded_sentence_is_similar(self):
        _, runs, similar = self.compare(
            "Merges combine small parts into larger sorted parts later.",
            "Later, larger sorted parts combine: merges, small parts.")
        self.assertEqual(runs, [])
        self.assertEqual(len(similar), 1)

    def test_html_tags_are_ignored(self):
        html = "<p>" + COPIED.replace(" ", "</b> <b>") + "</p>"
        _, runs, _ = self.compare(COPIED, html, name="post.html")
        self.assertEqual(len(runs), 1)


if __name__ == "__main__":
    unittest.main()
