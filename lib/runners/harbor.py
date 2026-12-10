"""Run shell examples against a pinned Harbor and a running Docker.

Each console block runs in bash from one scratch folder, so tasks and
jobs from earlier chapters are still there. Blocks with a file
attribute write their code into that folder first.
"""
import json
import os
import pathlib
import re
import shutil
import subprocess

LANGUAGE = "console"
SNAPSHOT = True
VERSION = "0.28.0"
ROOT = pathlib.Path(__file__).resolve().parents[2]
TOOL = ROOT / ".cache" / "tools" / f"harbor-{VERSION}"
# Rich tables and progress bars; e-reader fonts often lack these.
ASCII = str.maketrans({
    "│": "|", "┃": "|", "─": "-", "━": "-", "•": "-", "→": "->",
    **{c: "+" for c in "┏┓┗┛┡┩┳┻╇╈┼┬┴├┤└┘┌┐╭╮╰╯"},
})
_state = None


def reset(path, book):
    _open(path, clean=True)


def resume(path, book):
    """Keep the task and job files a restored snapshot just unpacked."""
    _open(path, clean=False)


def _open(path, clean):
    global _state
    _install()
    if subprocess.run(["docker", "info"], capture_output=True).returncode:
        raise SystemExit("harbor runner: start Docker first")
    if clean:
        _sweep(path)
        shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True, exist_ok=True)
    _state = path


def owned(rows, state):
    """Ids whose compose directory sits inside `state`.

    Harbor names each compose project from a random session id. The
    task directory is on the working-dir and config-files labels.
    `rows` are (id, working_dir, config_files).
    """
    root = pathlib.Path(state).resolve()
    found = []
    for cid, work, configs in rows:
        paths = [work, *(part.strip() for part in (configs or "").split(","))]
        if any(_inside(path, root) for path in paths):
            found.append(cid)
    return found


def _inside(path, root):
    if not path:
        return False
    candidate = pathlib.Path(path)
    if not candidate.is_absolute():
        return False
    return candidate.resolve().is_relative_to(root)


def _sweep(state):
    """Remove stopped containers this book's state directory created."""
    listed = subprocess.run(
        ["docker", "ps", "-aq", "--filter", "status=exited",
         "--format", "{{.ID}}"], capture_output=True, text=True)
    ids = listed.stdout.split()
    if listed.returncode or not ids:
        return
    inspected = subprocess.run(
        ["docker", "inspect", *ids], capture_output=True, text=True)
    if inspected.returncode:
        return
    try:
        items = json.loads(inspected.stdout)
    except ValueError:
        return
    rows = []
    for item in items:
        labels = (item.get("Config") or {}).get("Labels") or {}
        rows.append((
            item.get("Id"),
            labels.get("com.docker.compose.project.working_dir", ""),
            labels.get("com.docker.compose.project.config_files", ""),
        ))
    remove = owned(rows, state)
    if remove:
        subprocess.run(["docker", "rm", *remove], capture_output=True)


def write(name, text, append=False):
    """Write a file block's code to name, relative to the folder."""
    path = _state / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a" if append else "w") as f:
        f.write(text)
    if path.suffix == ".sh":
        path.chmod(0o755)


def run(code):
    """Return (ok, text) where text is the tidied terminal output."""
    p = subprocess.run(
        ["bash", "-e", "-o", "pipefail", "-c", code], cwd=_state,
        env=_env(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, timeout=1800)
    return p.returncode == 0, tidy(p.stdout.replace(str(_state), "."))


def tidy(text):
    """Drop what changes between runs, such as timings and IDs."""
    text = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", text)
    text = re.sub(r"__[A-Za-z0-9]{7}\b", "__xxxxxxx", text)
    text = re.sub(r"\b[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\b",
                  "<uuid>", text)
    text = re.sub(r"(sha256:[0-9a-f]{12})[0-9a-f]{52}", r"\1...", text)
    text = re.sub(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?Z?",
                  "<time>", text)
    lines = [line.rstrip().translate(ASCII) for line in text.splitlines()]
    # Keep table rows but not borders, so a job summary fits a page.
    return "\n".join(
        line for line in lines
        if line and not re.fullmatch(r"[+-]+", line)
        and not re.match(r"\s*\d+/\d+ .*\d:\d\d:\d\d|Total runtime", line))


def _env():
    return {
        **os.environ,
        "PATH": f"{TOOL / 'bin'}:{os.environ['PATH']}",
        "COLUMNS": "64",
        "NO_COLOR": "1",
        "TERM": "dumb",
        "PYTHONWARNINGS": "ignore",
        "HARBOR_TELEMETRY": "off",
    }


def _install():
    if (TOOL / "bin" / "harbor").exists():
        return
    subprocess.run(["uv", "venv", "-q", str(TOOL), "--python", "3.13"],
                   check=True)
    subprocess.run(["uv", "pip", "install", "-q", "--python",
                    str(TOOL / "bin" / "python"), f"harbor=={VERSION}"],
                   check=True)
