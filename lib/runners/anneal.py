"""Run console examples against cargo-anneal and its pinned toolchain.

Each console block runs in bash from one scratch folder, so the request,
sources and proofs from earlier chapters are still there. Blocks with a
file attribute write their code into that folder first.
"""
import os
import pathlib
import re
import shutil
import subprocess

LANGUAGE = "console"
SNAPSHOT = True
VERSION = "0.2.0-alpha.16"
Cargo = pathlib.Path.home() / ".cargo" / "bin"
_state = None


def reset(path, book):
    _open(path, clean=True)


def resume(path, book):
    _open(path, clean=False)


def _open(path, clean):
    global _state
    _install()
    if clean:
        shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True, exist_ok=True)
    _state = path


def write(name, text, append=False):
    """Write a file block's code to name, relative to the folder."""
    path = _state / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a" if append else "w") as f:
        f.write(text)


def run(code):
    """Return (ok, text) where text is the tidied terminal output."""
    p = subprocess.run(
        ["bash", "-e", "-o", "pipefail", "-c", code], cwd=_state,
        env=_env(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, timeout=1200)
    return p.returncode == 0, tidy(p.stdout.replace(str(_state), "."))


def tidy(text):
    """Drop what changes between runs, such as timings and hashes."""
    text = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", text)
    text = text.replace(str(pathlib.Path.home()), "~")
    text = re.sub(r"(sha256:)[0-9a-f]{12}[0-9a-f]+", r"\1...", text)
    text = re.sub(r"=\d+ms", "=<ms>", text)
    text = re.sub(r"receipt_sha256: [0-9a-f]+", "receipt_sha256: <hash>", text)
    lines = [line.rstrip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def _env():
    return {
        **os.environ,
        "PATH": f"{Cargo}:{os.environ['PATH']}",
        "COLUMNS": "64",
        "NO_COLOR": "1",
        "TERM": "dumb",
        "CARGO_TERM_COLOR": "never",
    }


def _install():
    """Install cargo-anneal and its toolchain once per machine."""
    env = _env()
    if shutil.which("cargo-anneal", path=env["PATH"]) is None:
        subprocess.run(
            ["cargo", "install", "--locked", "cargo-anneal",
             "--version", VERSION], env=env, check=True)
    subprocess.run(["cargo", "anneal", "setup", "--color", "never"],
                   env=env, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
