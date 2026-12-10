"""Run code blocks for runners/python.py in one shared namespace.

Reads one JSON-encoded block per line on stdin and answers each with
one JSON line, {"ok": bool, "out": text, "line": n}, on the original stdout. Like
the Python prompt, a block ending in an expression prints its repr.
Anything written straight to file descriptor 1, including by child
processes, goes to stderr so it can't break the replies.
"""
import ast
import contextlib
import io
import json
import os
import sys


def main():
    replies = os.fdopen(os.dup(1), "w")
    os.dup2(2, 1)
    namespace = {"__name__": "__book__"}
    for line in sys.stdin:
        ok, out, where = run(json.loads(line), namespace)
        replies.write(json.dumps({"ok": ok, "out": out, "line": where}) + "\n")
        replies.flush()


def run(code, namespace):
    buffer = io.StringIO()
    try:
        with contextlib.redirect_stdout(buffer):
            _exec(code, namespace)
    except Exception as e:
        return False, f"{type(e).__name__}: {e}", _line(e)
    return True, buffer.getvalue().rstrip("\n"), None


def _line(exc):
    """The line in the example, when the failure is in the block itself."""
    found = None
    tb = exc.__traceback__
    while tb is not None:
        if tb.tb_frame.f_code.co_filename == "<book>":
            found = tb.tb_lineno
        tb = tb.tb_next
    if found:
        return found
    return getattr(exc, "lineno", None) or None


def _exec(code, namespace):
    tree = ast.parse(code)
    last = tree.body.pop() if tree.body else None
    exec(compile(tree, "<book>", "exec"), namespace)
    if isinstance(last, ast.Expr):
        expr = compile(ast.Expression(last.value), "<book>", "eval")
        value = eval(expr, namespace)
        if value is not None:
            print(repr(value))
    elif last is not None:
        module = ast.Module(body=[last], type_ignores=[])
        exec(compile(module, "<book>", "exec"), namespace)


if __name__ == "__main__":
    main()
