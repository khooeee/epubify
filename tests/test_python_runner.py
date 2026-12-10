"""The Python runner reuses a virtualenv while its packages stay put."""
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "lib"))

from book import Book  # noqa: E402
from runners import python as runner  # noqa: E402


class VenvTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.state = self.root / "state"
        venv = self.root / "venv"
        (venv / "bin").mkdir(parents=True)
        (venv / "bin" / "python").write_text("")
        self.book = Book(root=self.root, title="T", version=1, author="A",
                         python="3.14", packages=["stim==1.16.0"])
        (venv / ".epubify-stamp").write_text(runner._stamp(self.book))
        self.addCleanup(runner._stop)

    def test_matching_stamp_does_not_reinstall(self):
        with mock.patch.object(runner, "_uv") as uv, \
                mock.patch.object(runner.subprocess, "Popen"):
            runner.reset(self.state, self.book)
        uv.assert_not_called()

    def test_a_new_package_reinstalls(self):
        self.book.packages = ["stim==9"]

        def fake_uv(*args):
            if args[0] == "venv":
                path = pathlib.Path(args[-1])
                (path / "bin").mkdir(parents=True, exist_ok=True)
                (path / "bin" / "python").write_text("")

        with mock.patch.object(runner, "_uv", side_effect=fake_uv) as uv, \
                mock.patch.object(runner.subprocess, "Popen"):
            runner.reset(self.state, self.book)
        self.assertGreaterEqual(uv.call_count, 1)


if __name__ == "__main__":
    unittest.main()
