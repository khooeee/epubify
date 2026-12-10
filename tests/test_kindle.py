"""Focused checks for lib/kindle.py. Never reaches Gmail."""
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "lib"))

from book import Book  # noqa: E402
from kindle import draft  # noqa: E402


class DraftTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dist = pathlib.Path(tmp.name)
        self.env = self.dist / ".env"
        self.env.write_text("KINDLE_EMAIL=me@kindle.com\n")
        self.book = Book(root=pathlib.Path("books/ab"), title="A, B",
                         version=2, author="C")
        self.epub = self.dist / "A, B v2.epub"
        self.epub.touch()
        patch = mock.patch("kindle.subprocess.run")
        self.run_gog = patch.start()
        self.addCleanup(patch.stop)
        self.run_gog.return_value.returncode = 0
        self.run_gog.return_value.stdout = ""
        self.run_gog.return_value.stderr = ""

    def draft(self):
        return draft(self.book, self.dist, self.env)

    def assert_stops(self, message):
        with self.assertRaises(SystemExit) as stop:
            self.draft()
        self.assertIn(message, str(stop.exception))

    def test_drafts_with_the_book_attached(self):
        self.assertEqual(self.draft(), "me@kindle.com")
        args = self.run_gog.call_args.args[0]
        self.assertEqual(args[:4], ["gog", "gmail", "drafts", "create"])
        self.assertIn("--gmail-no-send", args)
        self.assertIn("--to=me@kindle.com", args)
        self.assertIn("--subject=A, B v2", args)
        escaped = str(self.epub).replace(",", "\\,")
        self.assertIn(f"--attach={escaped}", args)

    def test_needs_a_kindle_address(self):
        self.env.write_text("KINDLE_EMAIL=\n")
        self.assert_stops("set KINDLE_EMAIL")
        self.run_gog.assert_not_called()

    def test_needs_a_built_book(self):
        self.epub.unlink()
        self.assert_stops("run bin/build ab")
        self.run_gog.assert_not_called()

    def test_reports_a_gog_failure(self):
        self.run_gog.return_value.returncode = 1
        self.run_gog.return_value.stderr = "denied\n"
        with mock.patch("sys.stderr") as err:
            self.assert_stops("couldn't create the draft")
        err.write.assert_any_call("denied\n")


if __name__ == "__main__":
    unittest.main()
