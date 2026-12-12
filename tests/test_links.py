"""Checks for the pandoc filter that links chapters and answers."""
import pathlib
import subprocess
import unittest

FILTER = (pathlib.Path(__file__).resolve().parent.parent
          / "lib" / "links.lua")

BOOK = """\
# Preface {.unnumbered}

%s

# One

## Exercises

1. Why?

# Two

## Exercises

1. How?

# Appendix A: Cheat Sheet {.unnumbered}

# Appendix B: Answers {.unnumbered}

## Chapter 1 {.unnumbered}

1. Because.

## Chapter 2 {.unnumbered}

1. Slowly.
"""


def pandoc(text):
    return subprocess.run(
        ["pandoc", "--from=markdown", "--to=html", "--wrap=none",
         f"--lua-filter={FILTER}"],
        input=BOOK % text, capture_output=True, text=True)


def build(text=""):
    result = pandoc(text)
    if result.returncode:
        raise AssertionError(result.stderr)
    return result.stdout


class MentionsTest(unittest.TestCase):
    def assertLinks(self, text, html):
        self.assertIn(f"<p>{html}</p>", build(text))

    def test_chapter_and_appendix(self):
        self.assertLinks(
            "See (chapter 2), or Appendix B.",
            'See (<a href="#chapter-2">chapter 2</a>), or '
            '<a href="#appendix-b">Appendix B</a>.')

    def test_mention_split_across_lines(self):
        self.assertLinks("Chapter\n2 explains.",
                         '<a href="#chapter-2">Chapter 2</a> explains.')

    def test_every_number_in_a_list(self):
        one, two = '<a href="#chapter-1">%s 1</a>', '<a href="#chapter-2">2</a>'
        for join in ("–", " and ", " to ", ", "):
            self.assertLinks(f"Chapters 1{join}2 agree.",
                             f"{one % 'Chapters'}{join}{two} agree.")

    def test_singular_takes_one_number(self):
        self.assertLinks("In chapter 1, 2 cats and 9 lives.",
                         'In <a href="#chapter-1">chapter 1</a>, '
                         "2 cats and 9 lives.")

    def test_leaves_other_text_alone(self):
        for text in ("This chapter has eight chapters.",
                     "An Appendix About cats."):
            self.assertLinks(text, text)

    def test_leaves_code_links_and_headings_alone(self):
        self.assertLinks("`chapter 2`", "<code>chapter 2</code>")
        self.assertLinks("[chapter 2](#appendix-a)",
                         '<a href="#appendix-a">chapter 2</a>')
        self.assertIn('<h2 id="after-chapter-2">After chapter 2</h2>',
                      build("## After chapter 2"))

    def test_links_inside_bold_and_lists(self):
        self.assertIn('<strong><a href="#chapter-2">chapter 2</a></strong>',
                      build("- **chapter 2**"))


class ExercisesTest(unittest.TestCase):
    def test_exercises_and_answers_link_to_each_other(self):
        html = build()
        for number in (1, 2):
            exercises = f"chapter-{number}-exercises"
            answers = f"chapter-{number}-answers"
            for name in (exercises, answers):
                self.assertEqual(html.count(f'id="{name}"'), 1)
                self.assertEqual(html.count(f'href="#{name}"'), 1)

    def test_links_follow_their_list(self):
        html = build()
        order = [html.index(part) for part in (
            'id="chapter-1-exercises"', "Why?", "#chapter-1-answers",
            'id="chapter-2"',
            'id="chapter-2-answers"', "Slowly.", "#chapter-2-exercises")]
        self.assertEqual(order, sorted(order))


class MissingTest(unittest.TestCase):
    def test_link_to_nowhere_fails(self):
        for text, target in (("See chapter 3.", "chapter-3"),
                             ("See Appendix C.", "appendix-c"),
                             ("[last](#chapter-9)", "chapter-9")):
            result = pandoc(text)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(f"#{target}", result.stderr)

    def test_missing_answers_fail(self):
        result = pandoc("# Three\n\n## Exercises\n\n1. When?")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("#chapter-3-answers", result.stderr)


if __name__ == "__main__":
    unittest.main()
