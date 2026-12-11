"""Checks for the EPUB pandoc builds: identity, plain code, cover title."""
import pathlib
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "lib"))

from book import Book  # noqa: E402
from epub import _args, _insert_title, _tag_cover  # noqa: E402


class ArgsTest(unittest.TestCase):
    def test_identifier_and_plain_code(self):
        book = Book(root=pathlib.Path("books/learn-stim"), title="Learn Stim",
                    version=2, author="C", subtitle="S", description="D")
        args = _args(book, [], None, pathlib.Path("styles"),
                     pathlib.Path("out.epub"))
        self.assertIn("--syntax-highlighting=none", args)
        self.assertIn("--metadata=identifier=urn:epubify:learn-stim:v2", args)
        self.assertIn("--toc-depth=1", args)


class CoverTest(unittest.TestCase):
    def test_titles_the_svg_and_not_the_head(self):
        xml = ("<html><head><title>page</title></head><body>"
               "<svg xmlns='x'><image/></svg></body></html>").encode()
        out = _insert_title(xml, "A & B").decode()
        self.assertIn("<svg xmlns='x'><title>A &amp; B</title><image/></svg>",
                      out)
        self.assertEqual(_insert_title(out.encode(), "A & B"), out.encode())

    def test_keeps_mimetype_stored_and_first(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        epub = pathlib.Path(tmp.name) / "Book v1.epub"
        with zipfile.ZipFile(epub, "w") as z:
            info = zipfile.ZipInfo("mimetype")
            info.compress_type = zipfile.ZIP_STORED
            z.writestr(info, "application/epub+zip")
            z.writestr("EPUB/text/cover.xhtml",
                       "<html><body><svg xmlns='x'><image/></svg></body></html>")
        _tag_cover(epub, "Learn Stim")
        with zipfile.ZipFile(epub) as z:
            self.assertEqual(z.namelist()[0], "mimetype")
            stored = z.getinfo("mimetype")
            self.assertEqual(stored.compress_type, zipfile.ZIP_STORED)
            cover = z.read("EPUB/text/cover.xhtml").decode()
        self.assertIn("<title>Learn Stim</title>", cover)


if __name__ == "__main__":
    unittest.main()
