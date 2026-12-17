"""Check complete Lean commands in order. Only successful blocks persist.

Recheck the file with each addition so even the final set of proofs is
checked together. Lean reports locations in the combined file, letting
us show just the new results. Book.lean doubles as a standalone listing.
"""
import json
import os
import subprocess

LANGUAGE = "lean"
VERSION = "4.37.0"
SNAPSHOT = True
_listing = None


def reset(path, book):
    path.mkdir(parents=True, exist_ok=True)
    resume(path, book)
    _listing.write_text("")


def resume(path, book):
    global _listing
    _listing = path / "Book.lean"


def run(code):
    previous = _listing.read_text()
    source = previous + code.rstrip("\n") + "\n\n"
    command = ["lean", f"+leanprover/lean4:v{VERSION}", "--stdin",
               "--json", "-DwarningAsError=true"]
    try:
        result = subprocess.run(command, input=source, text=True,
                                cwd=_listing.parent, capture_output=True,
                                env={**os.environ, "NO_COLOR": "1"})
    except FileNotFoundError:
        raise SystemExit("lean runner: install Lean using elan") from None
    try:
        messages = [json.loads(line) for line in result.stdout.splitlines()]
    except json.JSONDecodeError:
        raise SystemExit(f"unexpected Lean output: {result.stdout}") from None
    start = previous.count("\n") + 1
    output = []
    failed = False
    for msg in messages:
        if msg["severity"] == "error":
            if msg["kind"] == "hasSorry":
                raise SystemExit("lean runner: unfinished proof\n" + code)
            failed = True
        elif msg["pos"]["line"] < start or msg["isSilent"]:
            continue
        output.append(msg["data"])
    if result.returncode and not failed:
        raise SystemExit(f"lean runner failed: {result.stderr or result.stdout}")
    if not failed:
        _listing.write_text(source)
    return not failed, "\n".join(output)
