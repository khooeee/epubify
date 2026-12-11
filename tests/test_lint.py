"""Focused checks for lib/lint.py. Run from the repo root:

    python3 -m unittest
"""
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "lib"))

from book import Book  # noqa: E402
from lint import lint  # noqa: E402

TOML = '[book]\ntitle = "T"\nversion = 1\nauthor = "A"\n'
PREFACE = "# Preface {.unnumbered}\n\nHello.\n"
ANSWERS = "# Answers {.unnumbered}\n\n1. yes\n"

# Fixed words outside {body}: 14 (headings, bullets, exercise numbers).
CHAPTER = """# Title

## Body

{body}

## Summary

- one thing
- another thing

## Exercises

1. first
2. second
3. third
"""


def chapter(body_words=1486):
    return CHAPTER.format(body="word " * body_words)


class LintTest(unittest.TestCase):
    def check(self, files, toml=TOML):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = pathlib.Path(tmp.name)
        (root / "book.toml").write_text(toml)
        chapters = root / "chapters"
        chapters.mkdir()
        for name, text in files.items():
            (chapters / name).write_text(text)
        return lint(Book.load(root))

    def book(self, chapter_text):
        return self.check({
            "00-preface.md": PREFACE,
            "01-one.md": chapter_text,
            "90-answers.md": ANSWERS,
        })

    def test_clean(self):
        self.assertEqual(self.book(chapter()), [])

    def test_word_boundaries(self):
        self.assertEqual(self.book(chapter(586)), [])  # 600
        self.assertEqual(self.book(chapter(2486)), [])  # 2500
        self.assertEqual(len(self.book(chapter(585))), 1)  # 599
        self.assertEqual(len(self.book(chapter(2487))), 1)  # 2501

    def test_code_ignored_for_words_but_checked_for_width(self):
        text = chapter(1486) + "\n```sql\n" + "x" * 64 + "\n" + "y" * 65 + "\n```\n"
        problems = self.book(text)
        self.assertEqual(len(problems), 1)
        self.assertIn("65 chars", problems[0])

    def test_ending(self):
        no_summary = chapter().replace("## Summary", "## Recap")
        self.assertIn("Summary", self.book(no_summary)[0])
        no_bullets = chapter().replace("- one thing\n- another thing",
                                              "Some plain prose here.")
        self.assertIn("bullet", self.book(no_bullets)[0])
        two = chapter(1488).replace("3. third\n", "")
        self.assertIn("found 2", self.book(two)[0])
        six = chapter().replace("3. third", "3. third\n4. fourth\n5. fifth\n6. sixth")
        self.assertIn("found 6", self.book(six)[0])
        nested = chapter(1484).replace("3. third", "3. third\n   - hint a\n   - hint b")
        self.assertEqual(self.book(nested), [])

    def test_names(self):
        bad = self.check({
            "00-preface.md": PREFACE,
            "1-one.md": chapter(),
            "90-answers.md": ANSWERS,
        })
        self.assertEqual(len(bad), 1)
        self.assertIn("NN-slug", bad[0])
        dup = self.check({
            "00-preface.md": PREFACE,
            "01-one.md": chapter(),
            "01-two.md": chapter(),
            "90-answers.md": ANSWERS,
        })
        self.assertEqual(len(dup), 1)
        self.assertIn("prefix 01", dup[0])

    def test_answers_appendix(self):
        none = self.check({
            "00-preface.md": PREFACE,
            "01-one.md": chapter(),
        })
        self.assertIn("found 0", none[0])
        two = self.check({
            "00-preface.md": PREFACE,
            "01-one.md": chapter(),
            "90-answers.md": ANSWERS,
            "91-more-answers.md": ANSWERS,
        })
        self.assertIn("found 2", two[0])
        not_appendix = self.check({
            "00-preface.md": PREFACE,
            "01-one.md": chapter(),
            "02-answers.md": chapter(),
        })
        self.assertIn("found 0", not_appendix[0])

    def test_headings(self):
        no_heading = self.book("No heading here.\n")
        self.assertIn("start with", no_heading[0])
        twice = self.book(chapter() + "\n# Again\n")
        self.assertIn("only one", twice[0])
        preface = self.check({
            "00-preface.md": "# Preface\n\nHello.\n",
            "01-one.md": chapter(),
            "90-answers.md": ANSWERS,
        })
        self.assertIn("unnumbered", preface[0])
        numbered = self.book(chapter().replace("# Title", "# Title {.unnumbered}"))
        self.assertIn("unnumbered", numbered[0])

    def test_json_data_lines_exempt_from_width(self):
        text = chapter() + '\n```sql\n{"a": "' + "x" * 100 + '"}\n```\n'
        self.assertEqual(self.book(text), [])
        not_json = chapter() + "\n```js\n{ a: '" + "x" * 100 + "' }\n```\n"
        self.assertIn("chars", self.book(not_json)[0])

    def test_block_length(self):
        def block(lines, fence="sql"):
            return f"\n```{fence}\n" + "SELECT 1\n" * lines + "```\n"
        self.assertEqual(self.book(chapter() + block(8)), [])
        problems = self.book(chapter() + block(9))
        self.assertEqual(len(problems), 1)
        self.assertIn("9 lines, max 8", problems[0])
        hidden = chapter() + block(20, "{.sql .hide}") + "\n```{.sql .hide}\n" + "x" * 99 + "\n```\n"
        self.assertEqual(self.book(hidden), [])
        roomy = self.check({
            "00-preface.md": PREFACE,
            "01-one.md": chapter() + block(20),
            "90-answers.md": ANSWERS,
        }, TOML + "max_code_lines = 20\n")
        self.assertEqual(roomy, [])

    def test_unterminated_fence(self):
        text = chapter() + "\n```sql\nSELECT 1\n"
        problems = self.book(text)
        self.assertIn("never closes", problems[0])

    def test_fences_that_would_not_run(self):
        code = "SELECT 1\n"
        cases = {
            "no newline at the end": f"```sql\n{code}```",
            "space after the closer": f"```sql\n{code}``` \n",
            "space before the attributes": f"``` {{.sql}}\n{code}```\n",
            "space before the language": f"``` sql\n{code}```\n",
            "space after the opener": f"```sql \n{code}```\n",
            "four backticks": f"````sql\n{code}````\n",
            "extra words": f"```sql title\n{code}```\n",
            "missing closer": f"```sql\n{code}\n```sql\n{code}",
            "tildes": f"~~~sql\n{code}~~~\n",
            "indented": f"   ```sql\n   {code}   ```\n",
            "in a list": f"- ```sql\n  {code}  ```\n",
            "in a quote": f"> ```sql\n> {code}> ```\n",
        }
        for name, block in cases.items():
            with self.subTest(name):
                problems = self.book("# T\n\n" + block)
                self.assertTrue(any("won't run" in p for p in problems),
                                problems)

    def test_bad_closer_is_reported_once_on_its_line(self):
        good = "```sql\nSELECT 1\n```\n"
        text = chapter() + "\n```sql\nSELECT 1\n``` \n\n" + good
        problems = self.book(text)
        self.assertEqual(len(problems), 1)
        at = text.split("\n").index("``` ") + 1
        self.assertIn(f"01-one.md:{at}: close the block", problems[0])

    def test_fences_that_are_fine(self):
        for opener in ("```", "```sql", "```{.sql .hide}",
                       '```{.sql .append file="a b.sql"}'):
            with self.subTest(opener):
                text = chapter() + f"\n{opener}\nSELECT 1\n```\n"
                self.assertEqual(self.book(text), [])


if __name__ == "__main__":
    unittest.main()
