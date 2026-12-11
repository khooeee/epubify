# epubify

A collection of books written as Markdown and built into EPUBs.

## Code map

- `books/<slug>/` — one book: `book.toml` settings, `cover.svg` art,
  `chapters/*.md`, and `LICENSES.md`, the license check done on it.
- `books/bedtime-series.md` — the page that opens every book.
- `bin/build` — builds a book into `dist/`.
- `bin/send` — drafts an email to the user's Kindle with a book attached.
- `bin/overlap` — compares a book's wording with its sources.
- `lib/book.py` — reads `book.toml`.
- `lib/kindle.py` — makes that draft with `gog`.
- `lib/env.py` — reads the Kindle address from the user's `.env`.
- `lib/lint.py` — checks the skill's style rules.
- `lib/overlap.py` — finds the shared wording for `bin/overlap`.
- `lib/examples.py` — runs code blocks and inserts their output.
- `lib/cache.py` — lets a later build skip a Harbor book's unchanged
  chapters.
- `lib/runners/` — one runner per tool: `clickhouse.py`, `harbor.py`
  for shell examples against a pinned Harbor and Docker, and
  `python.py` with its `python_worker.py` subprocess.
- `lib/cover.py` — sets the lettering on the art and renders the cover.
- `lib/epub.py` — calls pandoc.
- `lib/links.lua` — the pandoc filter that links chapter mentions,
  exercises and answers.
- `styles/kindle.css` — the stylesheet for every book. The reader is
  grayscale e-ink at best, so the build leaves code uncolored and the
  styles use weight, underline, and dark rules instead of hue.
- `.agents/skills/make-epub/` — how to write a book the way the user
  likes. Linked from `.claude/skills/`.

## Check

`bin/build <slug> --check` runs a book's examples without building it.
Run it for each book you change. Harbor books skip leading chapters
that haven't changed since they last ran, unless the code that runs
them has; add `--fresh` to run every example. The build also lints
style rules; `--no-lint` skips that. Run `python3 -m unittest` for
`lib/` changes.
