"""Check a book against the make-epub skill's machine-checkable rules.

File names and order, headings, chapter length, code block length and
width, fences the build would skip, chapter endings, and the answers
appendix. Taste rules (one running example, idea before code, plain
words) stay human-only.
"""
import json
import re

from examples import FENCE

MIN_WORDS = 600
MAX_WORDS = 2500
MAX_CODE_WIDTH = 64

NAME = re.compile(r"^(\d{2})-[a-z0-9-]+\.md$")
WORD = re.compile(r"\w[\w'-]*")
BULLET = re.compile(r"\s*[-*]\s+\S")
ITEM = re.compile(r"(?:[-*]|\d+[.)])\s+\S")  # top level only
# A fence that isn't three backticks at the left margin: indented, in a
# list or quote, or made of tildes.
ODD_FENCE = re.compile(r"(?:[\s>*+-]|\d+[.)])*(?:```|~~~)")


def lint(book):
    """Return ["file:line: message", ...], empty when the book is clean."""
    out = []
    prefixes = {}
    for chapter in book.chapters:
        match = NAME.match(chapter.name)
        if match:
            prefixes.setdefault(match.group(1), []).append(chapter.name)
        out.extend(_lint_file(chapter, book.max_code_lines))
    for prefix in sorted(prefixes):
        names = prefixes[prefix]
        if len(names) > 1:
            out.append(f"book: prefix {prefix} used by {', '.join(names)}")
    answers = [c for c in book.chapters
               if "answer" in c.name and _number(c.name) >= 90]
    if len(answers) != 1:
        out.append(f"book: want one *answers* appendix, found {len(answers)}")
    return out


def _lint_file(path, max_lines):
    match = NAME.match(path.name)
    if not match:
        return [f"{path.name}:1: name it NN-slug.md so chapters sort in order"]
    number = _number(path.name)
    kind = "preface" if number == 0 else "appendix" if number >= 90 else "chapter"
    text = path.read_text()
    prose, blocks, opener = _split(text.splitlines())
    out = []
    if opener is not None:
        out.append(f"{path.name}:{opener}: fenced block never closes")
    out.extend(_lint_fences(path.name, text, prose, blocks))
    out.extend(_lint_head(path.name, prose, kind))
    if kind == "chapter":
        out.extend(_lint_words(path.name, prose))
        out.extend(_lint_ending(path.name, prose))
    for block in blocks:
        out.extend(_lint_code(path.name, block, max_lines))
    return out


def _number(name):
    match = NAME.match(name)
    return int(match.group(1)) if match else -1


def _split(lines):
    """Split lines into (prose, blocks, bad_fence), with 1-based numbers.

    Each block is (opening line, fence classes, [(number, line), ...]).
    """
    prose, blocks, block = [], [], None
    for number, line in enumerate(lines, 1):
        if line.startswith("```"):
            if block is None:
                classes = line[3:].strip("{} ").replace(".", " ").split()
                block = (number, classes, [])
            else:
                blocks.append(block)
                block = None
        elif block is None:
            prose.append((number, line))
        else:
            block[2].append((number, line))
    return prose, blocks, block[0] if block else None


def _lint_fences(name, text, prose, blocks):
    """Report fenced blocks that examples.FENCE misses, so never run."""
    out = []
    for number, line in prose:
        if ODD_FENCE.match(line):
            out.append(f"{name}:{number}: start the fence with ``` "
                       "at the left margin, or it won't run")
    lines = text.splitlines(keepends=True)
    for opener, _, code in blocks:
        closer = opener + len(code) + 1
        block = lines[opener - 1:closer]
        if block[-1] != "```\n":
            out.append(f"{name}:{closer}: close the block with just ``` "
                       "and a newline, or it won't run")
        elif block[0] != "```\n" and not FENCE.fullmatch("".join(block)):
            out.append(f"{name}:{opener}: open the block with ```lang "
                       "or ```{.lang}, no spaces around it, or it won't run")
    return out


def _lint_head(name, prose, kind):
    nonblank = [(n, line) for n, line in prose if line.strip()]
    if not nonblank or not nonblank[0][1].startswith("# "):
        return [f"{name}:1: start with one '# Heading'"]
    top_number, top = nonblank[0]
    out = []
    for number, line in nonblank[1:]:
        if line.startswith("# "):
            out.append(f"{name}:{number}: only one '# Heading' per file")
    marked = "{.unnumbered}" in top
    if kind == "chapter" and marked:
        out.append(f"{name}:{top_number}: chapters are numbered, drop '{{.unnumbered}}'")
    if kind in ("preface", "appendix") and not marked:
        out.append(f"{name}:{top_number}: mark the heading '{{.unnumbered}}'")
    return out


def _lint_words(name, prose):
    count = len(WORD.findall(" ".join(line for _, line in prose)))
    if count < MIN_WORDS or count > MAX_WORDS:
        return [f"{name}:1: {count} words, want {MIN_WORDS}-{MAX_WORDS}"]
    return []


def _lint_ending(name, prose):
    heads = [(n, line[3:].strip()) for n, line in prose if line.startswith("## ")]
    if len(heads) < 2 or [h for _, h in heads[-2:]] != ["Summary", "Exercises"]:
        return [f"{name}:1: end with '## Summary' bullets, then '## Exercises'"]
    sum_at, ex_at = heads[-2][0], heads[-1][0]
    summary = [line for n, line in prose if sum_at < n < ex_at]
    exercises = [line for n, line in prose if n > ex_at]
    out = []
    if not any(BULLET.match(line) for line in summary):
        out.append(f"{name}:{sum_at}: '## Summary' wants bullet points")
    found = sum(1 for line in exercises if ITEM.match(line))
    if found < 3 or found > 5:
        out.append(f"{name}:{ex_at}: want 3-5 exercises, found {found}")
    return out


def _lint_code(name, block, max_lines):
    opener, classes, lines = block
    if "hide" in classes:  # never printed
        return []
    out = []
    if len(lines) > max_lines:
        out.append(f"{name}:{opener}: code block is {len(lines)} lines, max {max_lines}")
    for n, line in lines:
        if len(line) <= MAX_CODE_WIDTH or _is_json(line):
            continue
        out.append(f"{name}:{n}: code line is {len(line)} chars, max {MAX_CODE_WIDTH}")
    return out


def _is_json(line):
    """Single-line JSON data (JSONEachRow) can't wrap, so width is exempt."""
    try:
        json.loads(line)
    except ValueError:
        return False
    return True
