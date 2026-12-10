"""Draft a Gmail message that carries a built book to a Kindle."""
import subprocess
import sys

from env import read_env


def draft(book, dist, env_file):
    """Save the draft and return the address it's for."""
    to = read_env(env_file).get("KINDLE_EMAIL")
    if not to:
        sys.exit(f"set KINDLE_EMAIL in {env_file}")
    epub = dist / book.filename
    if not epub.exists():
        sys.exit(f"{epub.name} isn't built; run bin/build {book.root.name}")
    attachment = str(epub).replace(",", "\\,")  # gog splits on commas
    # Amazon uses the subject as the title in the Kindle library.
    subject = book.filename.removesuffix(".epub")
    args = ["gog", "gmail", "drafts", "create", "--no-input",
            "--gmail-no-send", f"--to={to}", f"--subject={subject}",
            f"--body={book.title}",  # gog rejects an empty body
            f"--attach={attachment}"]
    try:
        result = subprocess.run(args, capture_output=True, text=True)
    except FileNotFoundError:
        sys.exit("install gog first: brew install gogcli")
    if result.stderr:
        sys.stderr.write(result.stderr)
    if result.returncode:
        if result.stdout:
            sys.stderr.write(result.stdout)
        sys.exit("gog couldn't create the draft")
    return to
