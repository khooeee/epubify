"""Run Python examples in one long-lived process with pinned packages.

Each build makes a fresh uv virtualenv under the state path, using the
book's `python` version and `packages` from book.toml. Blocks share one
namespace, so later examples can use names defined by earlier ones.
"""
import atexit
import json
import os
import pathlib
import shutil
import subprocess

LANGUAGE = "python"
WORKER = pathlib.Path(__file__).with_name("python_worker.py")
_worker = None


def reset(path, book):
    global _worker
    path = path.resolve()
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True)
    venv = path / "venv"
    _uv("venv", "--python", book.python or "3", str(venv))
    python = venv / "bin" / "python"
    if book.packages:
        _uv("pip", "install", "--python", str(python), *book.packages)
    env = {**os.environ, "PYTHONHASHSEED": "0", "TZ": "UTC"}
    _worker = subprocess.Popen(
        [str(python), str(WORKER)], cwd=path, env=env, text=True,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    atexit.register(_worker.kill)


def run(code):
    """Return (ok, text) where text is the printed output or the error."""
    _worker.stdin.write(json.dumps(code) + "\n")
    _worker.stdin.flush()
    line = _worker.stdout.readline()
    if not line:
        return False, "the Python worker exited"
    reply = json.loads(line)
    return reply["ok"], reply["out"]


def _uv(*args):
    subprocess.run(["uv", *args, "--quiet"], check=True)
