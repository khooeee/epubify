"""Run Python examples in one long-lived process with pinned packages.

The virtualenv lives next to the state directory and is kept while
`python` and `packages` in book.toml stay the same. Each build still
starts a fresh workspace and a fresh interpreter, so names from an
earlier build are gone. Blocks in one build share a namespace.
"""
import atexit
import json
import os
import pathlib
import shutil
import subprocess

LANGUAGE = "python"
WORKER = pathlib.Path(__file__).with_name("python_worker.py")
last_line = None
_worker = None
_hooked = False


def reset(path, book):
    _start(path, book, clean=True)


def _start(path, book, clean):
    global _worker, _hooked
    _stop()
    path = path.resolve()
    path.mkdir(parents=True, exist_ok=True)
    if clean:
        for child in path.iterdir():
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
    python = _venv(path.parent / "venv", book)
    env = {**os.environ, "PYTHONHASHSEED": "0", "TZ": "UTC"}
    _worker = subprocess.Popen(
        [str(python), str(WORKER)], cwd=path, env=env, text=True,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    if not _hooked:
        atexit.register(_stop)
        _hooked = True


def run(code):
    """Return (ok, text) where text is the printed output or the error."""
    global last_line
    _worker.stdin.write(json.dumps(code) + "\n")
    _worker.stdin.flush()
    line = _worker.stdout.readline()
    if not line:
        last_line = None
        return False, "the Python worker exited"
    reply = json.loads(line)
    last_line = reply.get("line")
    return reply["ok"], reply["out"]


def _stop():
    global _worker
    if _worker is None:
        return
    if _worker.poll() is None:
        _worker.kill()
        try:
            _worker.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass
    _worker = None


def _venv(venv, book):
    """Return the env's Python, creating it when the stamp differs."""
    stamp = _stamp(book)
    stamp_path = venv / ".epubify-stamp"
    python = venv / "bin" / "python"
    current = stamp_path.is_file() and stamp_path.read_text() == stamp
    if current and python.exists():
        return python
    shutil.rmtree(venv, ignore_errors=True)
    _uv("venv", "--python", book.python or "3", str(venv))
    if book.packages:
        _uv("pip", "install", "--python", str(python), *book.packages)
    stamp_path.write_text(stamp)
    return python


def _stamp(book):
    return (book.python or "3") + "\n" + "\n".join(book.packages) + "\n"


def _uv(*args):
    subprocess.run(["uv", *args, "--quiet"], check=True)
