"""Checks for how the harbor runner tidies terminal output."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "lib"))

from runners.harbor import owned, tidy  # noqa: E402


class TidyTest(unittest.TestCase):
    def test_drops_timings_and_masks_ids(self):
        raw = ("  1/1 Mean: 1.000 ━━━━ 0:00:07 0:00:00\n"
               "Total runtime: 7s\n"
               "jobs/first/hello__5SbbyQ4/result.json\n")
        self.assertEqual(tidy(raw), "jobs/first/hello__xxxxxxx/result.json")

    def test_keeps_log_times(self):
        raw = '1.2.3.4 - - [09/Dec/2026:10:00:07 +0000] "GET /"'
        self.assertEqual(tidy(raw), raw)

    def test_shortens_digests(self):
        raw = "digest = \"sha256:" + "ab" * 32 + "\""
        self.assertEqual(tidy(raw), 'digest = "sha256:abababababab..."')

    def test_tables_keep_rows_only(self):
        raw = "┏━━┳━━┓\n┃ a┃ b┃\n\n│ 1│ 2│\n└──┴──┘\n"
        self.assertEqual(tidy(raw), "| a| b|\n| 1| 2|")


class OwnedTest(unittest.TestCase):
    def test_keeps_containers_from_this_state_directory(self):
        root = pathlib.Path("/tmp/epubify-state")
        rows = [
            ("a", "/tmp/epubify-state/task/environment", ""),
            ("b", "/tmp/other", "/tmp/epubify-state/task/compose.yaml"),
            ("c", "/tmp/epubify-state-other/environment", ""),
            ("d", "", ""),
        ]
        self.assertEqual(owned(rows, root), ["a", "b"])


if __name__ == "__main__":
    unittest.main()
