"""Focused checks for lib/epub.py. Run from the repo root:

    python3 -m unittest
"""
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "lib"))

from book import Book  # noqa: E402
from epub import make_epub  # noqa: E402


class EpubTest(unittest.TestCase):
    def test_code_stays_uncolored(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = pathlib.Path(tmp.name)
        book = Book(root, "Learn Gray", 1, "Ann Lee")
        chapter = root / "01-gray.md"
        chapter.write_text("# Gray\n")
        with mock.patch("epub.subprocess.run") as run:
            target = make_epub(book, [chapter], None, root / "styles",
                               root / "dist")
        args = run.call_args.args[0]
        self.assertEqual(target, root / "dist" / "Learn Gray v1.epub")
        self.assertIn("--syntax-highlighting=none", args)
        self.assertIn(f"--css={root / 'styles' / 'kindle.css'}", args)
        run.assert_called_once()
        self.assertTrue(run.call_args.kwargs["check"])


if __name__ == "__main__":
    unittest.main()
