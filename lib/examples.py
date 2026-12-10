"""Run a book's code examples and insert their real output.

A fenced block in the runner's language runs in chapter order, so
later examples can use tables made by earlier ones. Classes on the
fence change that:

    .norun  show the code, don't run it
    .quiet  run it, don't show the output
    .error  it must fail; show the error message
    .hide   run it, show neither code nor output

A block of any language with file="path" writes its code to that path
in the runner's working folder, then shows the path above the code.
Add .append to add to the file instead of replacing it.

Output longer than the book's max_output_lines is cut short.
"""
import importlib
import re
import sys

FENCE = re.compile(r"^```(\{[^}\n]*\}|\w+)\n(.*?)^```\n", re.M | re.S)
ATTR = re.compile(r'(\w+)="([^"]*)"')
FLAGS = {"norun", "quiet", "error", "hide", "append"}


def render_examples(book, cache):
    """Write processed chapters to cache and return their paths."""
    cache.mkdir(parents=True)
    runner = None
    if book.runner:
        runner = importlib.import_module(f"runners.{book.runner}")
        runner.reset(cache / "state", book)
    out = []
    for chapter in book.chapters:
        text = FENCE.sub(
            lambda m: _render(m, runner, chapter.name,
                              book.max_output_lines),
            chapter.read_text())
        path = cache / chapter.name
        path.write_text(text)
        out.append(path)
    return out


def _render(match, runner, where, max_lines):
    block, fence, code = match.group(0), match.group(1), match.group(2)
    attrs = dict(ATTR.findall(fence))
    classes = ATTR.sub("", fence).strip("{}").replace(".", " ").split()
    if "file" in attrs:
        return _write(runner, attrs["file"], code, classes, where)
    output = ""
    if runner and runner.LANGUAGE in classes and "norun" not in classes:
        output = _run(runner, code, "error" in classes, where)
    if "hide" in classes:
        return ""
    if "quiet" in classes or not output:
        return block
    lines = output.splitlines()
    if len(lines) > max_lines:
        lines = lines[:max_lines] + ["..."]
    shown = f"```{runner.LANGUAGE}\n{code}```\n"
    return shown + "\n```text\n" + "\n".join(lines) + "\n```\n"


def _write(runner, name, code, classes, where):
    if not hasattr(runner, "write"):
        sys.exit(f"{where}: this book's runner can't write {name}")
    runner.write(name, code, append="append" in classes)
    if "hide" in classes:
        return ""
    language = next((c for c in classes if c not in FLAGS), "text")
    return f"`{name}`\n\n```{language}\n{code}```\n"


def _run(runner, code, expect_error, where):
    ok, output = runner.run(code)
    if ok == expect_error:
        want = "an error" if expect_error else "success"
        sys.exit(f"{where}: expected {want} from\n{code}\n{output}")
    return output
