"""Focused checks for lib/cover.py. Run from the repo root:

    python3 -m unittest
"""
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "lib"))

from book import Book  # noqa: E402
from cover import make_cover  # noqa: E402

ART = '<svg xmlns="http://www.w3.org/2000/svg"><rect/></svg>\n'


class CoverTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.cache = self.root / "cache"
        self.book = Book(self.root, "Learn R & D", 1, "Ann Lee",
                         subtitle="From <zero>")

    def test_no_art_means_no_cover(self):
        self.assertIsNone(make_cover(self.book, self.cache))

    def test_ready_made_cover_wins(self):
        (self.root / "cover.svg").write_text(ART)
        (self.root / "cover.png").write_bytes(b"png")
        self.assertEqual(make_cover(self.book, self.cache),
                         self.root / "cover.png")

    def test_long_title_uses_three_wider_lines(self):
        (self.root / "cover.svg").write_text(ART)
        self.book.title = "Proving Software with Lean 4 Proofs"
        with mock.patch("cover.subprocess.run"):
            make_cover(self.book, self.cache)
        svg = (self.cache / "cover.svg").read_text()
        self.assertEqual(svg.count('font-weight="bold"'), 3)
        self.assertIn(">Lean 4 Proofs<", svg)

    def test_lettering_goes_on_top_of_the_art(self):
        (self.root / "cover.svg").write_text(ART)
        with mock.patch("cover.subprocess.run"):
            png = make_cover(self.book, self.cache)
        self.assertEqual(png, self.cache / "cover.png")
        svg = (self.cache / "cover.svg").read_text()
        self.assertEqual(svg.count("</svg>"), 1)
        order = [svg.index(text) for text in
                 ("<rect/>", ">BEDTIME SERIES<", ">Learn R &amp;<", ">D<",
                  ">From &lt;zero&gt;<", ">ANN LEE<", "</svg>")]
        self.assertEqual(order, sorted(order))


if __name__ == "__main__":
    unittest.main()
