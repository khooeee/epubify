"""Run a book's code examples and insert their real output.

Chapters run in order and share one state directory. A runner that sets
SNAPSHOT can resume from the last unchanged chapter, unless the build
is fresh; see cache.py.
A fenced block in the runner's language runs in that same order, so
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

import cache

FENCE = re.compile(r"^```(\{[^}\n]*\}|\w+)\n(.*?)^```\n", re.M | re.S)
ATTR = re.compile(r'(\w+)="([^"]*)"')
FLAGS = {"norun", "quiet", "error", "hide", "append"}


def render_examples(book, cache_dir, fresh=False):
    """Write processed chapters under cache_dir/rendered and return them.

    `fresh` runs every example, even in chapters that haven't changed.
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    runner = None
    if book.runner:
        runner = importlib.import_module(f"runners.{book.runner}")
    return _render_book(book, cache_dir, runner, fresh)


def _render_book(book, cache_dir, runner, fresh=False):
    rendered = cache_dir / "rendered"
    rendered.mkdir(parents=True, exist_ok=True)
    state = cache_dir / "state"
    snaps = cache_dir / "snaps"
    chapters = list(book.chapters)
    hashes = {c.name: cache.chapter_hash(c) for c in chapters}
    token = cache.stamp(book, runner)
    manifest = cache.load_manifest(cache_dir / "manifest.json")
    start = 0
    if _snapshots(runner) and not fresh:
        start = cache.resume_at(
            [c.name for c in chapters], hashes, manifest, token,
            rendered, snaps)
    if start:
        print(f"skipped {start} unchanged chapters (--fresh runs them)")
    if runner and start < len(chapters):
        if start == 0:
            runner.reset(state, book)
        else:
            cache.restore(snaps / f"{chapters[start - 1].name}.tar", state)
            runner.resume(state, book)
    done = []
    if _snapshots(runner) and manifest and manifest.get("stamp") == token:
        done = list(manifest.get("chapters") or [])[:start]
    if _snapshots(runner) and start < len(chapters):
        cache.save_manifest(cache_dir / "manifest.json", token, done)
    out = []
    for index, chapter in enumerate(chapters):
        path = rendered / chapter.name
        if index >= start:
            text = FENCE.sub(
                lambda m, name=chapter.name: _render(
                    m, runner, name, book.max_output_lines),
                chapter.read_text())
            path.write_text(text)
            if _snapshots(runner):
                cache.snapshot(state, snaps / f"{chapter.name}.tar")
                done.append({"name": chapter.name,
                             "source": hashes[chapter.name]})
                cache.save_manifest(cache_dir / "manifest.json", token, done)
        out.append(path)
    names = {c.name for c in chapters}
    cache.drop_unknown(rendered, names)
    if _snapshots(runner):
        cache.drop_unknown(snaps, {f"{name}.tar" for name in names})
    return out


def _snapshots(runner):
    return bool(runner and getattr(runner, "SNAPSHOT", False)
                and hasattr(runner, "resume"))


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
        line = getattr(runner, "last_line", None)
        at = f"{where}:{line}" if line else where
        sys.exit(f"{at}: expected {want} from\n{code}\n{output}")
    return output
