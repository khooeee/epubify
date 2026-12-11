"""Remember a book's example state so a later build can resume.

A runner with SNAPSHOT keeps everything later chapters need in its
state directory. After each chapter the directory is packed into
.cache/<slug>/snaps/. The next build restores the last unchanged
chapter and runs from there. The Python runner is not one of these:
its memory lives in the worker process, which a directory cannot hold.
ClickHouse is not either.
Packing its data directory after every chapter is larger than rerunning
the queries.
"""
import hashlib
import json
import pathlib
import shutil
import sys
import tarfile

LIB = pathlib.Path(__file__).resolve().parent


def stamp(book, runner):
    """A token that changes when rerunning would change the results."""
    version = getattr(runner, "VERSION", "") if runner else ""
    return "|".join([book.runner, book.python, ",".join(book.packages),
                     str(book.max_output_lines), str(version),
                     _code_hash(book.runner)])


def _code_hash(runner_name):
    """Hash the code that runs this book's examples and tidies output.

    Only this book's runner counts, along with any helper that shares
    its prefix, as python_worker.py does. Editing one runner shouldn't
    cost another runner's book a full rerun.
    """
    runners = sorted((LIB / "runners").glob(f"{runner_name}*.py"))
    digest = hashlib.sha256()
    for path in [LIB / "cache.py", LIB / "examples.py", *runners]:
        digest.update(path.read_bytes())
    return digest.hexdigest()


def chapter_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_manifest(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def save_manifest(path, token, chapters):
    path.write_text(json.dumps({"stamp": token, "chapters": chapters}) + "\n")


def resume_at(names, hashes, manifest, token, rendered, snaps):
    """Index of the first chapter to run. Earlier ones are still valid."""
    if not manifest or manifest.get("stamp") != token:
        return 0
    recorded = manifest.get("chapters") or []
    start = 0
    for name in names:
        if start >= len(recorded):
            break
        row = recorded[start]
        if row.get("name") != name or row.get("source") != hashes.get(name):
            break
        if not (snaps / f"{name}.tar").is_file():
            break
        if not (rendered / name).is_file():
            break
        start += 1
    return start


def snapshot(state, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    state.mkdir(parents=True, exist_ok=True)
    with tarfile.open(dest, "w") as tar:
        for path in sorted(state.rglob("*")):
            tar.add(path, arcname=path.relative_to(state), recursive=False)


def restore(snapshot_path, state):
    shutil.rmtree(state, ignore_errors=True)
    state.mkdir(parents=True)
    with tarfile.open(snapshot_path) as tar:
        _extract(tar, state)


def drop_unknown(directory, names):
    """Delete files in `directory` whose names are not in `names`."""
    if not directory.exists():
        return
    for path in directory.iterdir():
        if path.is_file() and path.name not in names:
            path.unlink()


def _extract(tar, dest):
    dest = dest.resolve()
    kwargs = {}
    if sys.version_info >= (3, 12):
        kwargs["filter"] = "data"
    else:
        for member in tar.getmembers():
            _check_member(member, dest)
    tar.extractall(dest, **kwargs)


def _check_member(member, dest):
    name = pathlib.Path(member.name)
    if name.is_absolute() or ".." in name.parts:
        raise SystemExit(f"refusing to extract {member.name}")
    target = (dest / name).resolve()
    if dest != target and dest not in target.parents:
        raise SystemExit(f"refusing to extract {member.name}")
