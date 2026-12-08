"""Run a book's code examples and insert their real output.

A fenced block in the runner's language runs in chapter order, so
later examples can use tables made by earlier ones. Classes on the
fence change that:

    .norun  show the code, don't run it
    .quiet  run it, don't show the output
    .error  it must fail; show the error message
"""
import importlib
import re
import sys

FENCE = re.compile(r"^```(\{[^}\n]*\}|\w+)\n(.*?)^```\n", re.M | re.S)
MAX_LINES = 30


def render_examples(book, cache):
    """Write processed chapters to cache and return their paths."""
    cache.mkdir(parents=True)
    runner = None
    if book.runner:
        runner = importlib.import_module(f"runners.{book.runner}")
        runner.reset(cache / "state")
    out = []
    for chapter in book.chapters:
        text = chapter.read_text()
        if runner:
            text = FENCE.sub(
                lambda m: _render(m, runner, chapter.name), text)
        path = cache / chapter.name
        path.write_text(text)
        out.append(path)
    return out


def _render(match, runner, where):
    block, fence, code = match.group(0), match.group(1), match.group(2)
    classes = fence.strip("{}").replace(".", " ").split()
    if runner.LANGUAGE not in classes or "norun" in classes:
        return block
    ok, output = runner.run(code)
    expect_error = "error" in classes
    if ok == expect_error:
        want = "an error" if expect_error else "success"
        sys.exit(f"{where}: expected {want} from\n{code}\n{output}")
    if "quiet" in classes or not output:
        return block
    lines = output.splitlines()
    if len(lines) > MAX_LINES:
        lines = lines[:MAX_LINES] + ["..."]
    shown = f"```{runner.LANGUAGE}\n{code}```\n"
    return shown + "\n```text\n" + "\n".join(lines) + "\n```\n"
