"""Run SQL examples with clickhouse local against a persistent path."""
import os
import re
import shutil
import subprocess

LANGUAGE = "sql"
BINARY = shutil.which("clickhouse") or "/opt/homebrew/bin/clickhouse"
PRETTY = [
    "--output_format_pretty_row_numbers=0",
    "--output_format_pretty_color=0",
    "--output_format_pretty_single_large_number_tip_threshold=0",
    "--output_format_pretty_display_footer_column_names=0",
    "--output_format_pretty_max_value_width=60",
]
# E-reader fonts often lack these glyphs.
ASCII = str.maketrans({"│": "|", "├": "|", "└": "`", "─": "-"})
_state = None


def reset(path, book):
    global _state
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True)
    _state = path


def run(sql):
    """Return (ok, text) where text is the result or the error."""
    args = [BINARY, "local", "--path", str(_state), *PRETTY]
    # --output-format overrides a query's own FORMAT clause.
    if re.search(r"^\s*EXPLAIN\b(?!\s+ESTIMATE)", sql, re.I):
        args.append("--output-format=TSVRaw")
    elif not re.search(r"\bFORMAT \w+;?\s*$", sql, re.M):
        args.append("--output-format=PrettySpaceNoEscapes")
    p = subprocess.run(args, input=sql, capture_output=True, text=True,
                       env={**os.environ, "TZ": "UTC"})
    if p.returncode == 0:
        out = p.stdout.rstrip("\n").replace("ᴺᵁᴸᴸ", "NULL")
        return True, out.translate(ASCII)
    return False, _error_line(p.stderr)


def _error_line(err):
    m = re.search(r"Code: \d+\. DB::Exception: (.*?) \((\w+)\)", err, re.S)
    if not m:
        return err.strip().splitlines()[0]
    msg = re.sub(r"\s+", " ", m.group(1)).split(". Stack trace")[0]
    return f"{msg.rstrip('.')} ({m.group(2)})"
