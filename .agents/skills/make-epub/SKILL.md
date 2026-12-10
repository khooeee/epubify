---
name: make-epub
description: >-
  Writes or revises a book in this repo and builds it into an EPUB for the
  user's e-reader. Use when the user asks for an EPUB, an ebook, or a book to
  learn a topic, or asks to change one of the books in books/.
---

# Make EPUB

Write a book as Markdown chapters in `books/<slug>/`, then build it with
`bin/build <slug>`. The build checks style rules, runs every code
example, inserts the real output, and makes the EPUB in the output
folder.

## Settings

Edit these to change every book. A book can override the two line
limits with `max_code_lines` and `max_output_lines` in `book.toml`,
but only when the user asks.

| Setting | Value |
|---|---|
| Output folder | `dist/` |
| File name | `<Title> v<version>.epub` |
| Chapter length | 600–2,500 words |
| Code block length | 8 lines at most, except `.hide` blocks |
| Code line width | 64 characters at most, except JSON data lines |
| Output length | 10 lines at most; the build cuts longer output |
| Chapter ending | Ends with `## Summary` bullets, then `## Exercises` (3–5 items) |
| Exercise answers | One appendix at the end of the book |

## Preferences

The user's taste in books. When they say how they want books, add it here.

- Read before bedtime, away from a computer screen. Prose carries
  each idea; code is a short illustration, never something to type
  along with.
- One running example that grows through the book.
- Lead each section with the idea, then show it in a few lines of
  code or output. Hide setup the reader doesn't need to see.
- Exercises are questions to answer in your head, not code to run.
- Short sentences and plain words. No filler.
- Every runnable example is tested. Never hand-write output.
- Say which version of the tool the book was tested against.

## New book

1. Pick a short slug, such as `learn-clickhouse`. Make
   `books/<slug>/book.toml`:

   ```toml
   [book]
   title = "Learn ClickHouse"
   subtitle = "From first query to production"
   author = "Chris Khoo"
   version = 1
   runner = "clickhouse"   # or "" if examples can't run
   description = "One sentence for the e-reader's library."
   ```

   A Python book sets `runner = "python"`, pins its libraries with
   `packages = ["stim==1.16.0"]`, and can pick a version with
   `python = "3.14"` when a library lacks wheels for newer ones.

2. Outline the chapters before writing. Name files so they sort in
   reading order in `books/<slug>/chapters/`: `00-preface.md`,
   `01-...md`, then appendices as `90-...md`. Each file starts with one
   `#` heading. Mark the preface and appendices `{.unnumbered}`.
3. Check facts that change between versions against current docs
   before writing them. Prefer stable concepts over version trivia.
4. Write each chapter. Keep it to one idea, with the settings above.
5. Build and fix every failing example and style violation. Then
   report the EPUB's path.

## Code examples

A fenced block in the runner's language runs in chapter order against
one shared state, so later chapters can use earlier tables. Fence
classes change that:

- ` ```{.sql .norun} ` shows code that needs a cluster, cloud, or
  network.
- ` ```{.sql .quiet} ` runs setup without showing its output.
- ` ```{.sql .hide} ` runs setup without showing the code or output.
  Use it for anything the reader doesn't need to read.
- ` ```{.sql .error} ` must fail; the book shows the error message.
- ` ```{.toml file="path"} ` writes the code to that path in the shared
  state, shows the path above the code, and runs nothing. Add
  `.append` to add to the file instead, so a long file can be shown
  in short blocks. Use it for any file the reader creates, in any
  language. Needs a runner with `write`.

Other languages, such as `bash` or `toml`, never run. Keep results
short: limit rows and columns so they fit a small screen.

So readers get the same output as the book:

- Generate sample data deterministically, for example from hashes of
  row numbers, never from random functions or the current time.
- Keep the shared dataset unchanged after the setup chapter. Examples
  that update, delete or expire data work on a copy and drop it.
- Drop every table a chapter creates for a demo before it ends.
- Name every result column, so headers stay short and readable.

The Python runner keeps one interpreter for the whole book, in a
fresh uv virtualenv with the book's pinned packages. A block that ends
in an expression prints its value, like the Python prompt. Pass seeds
to anything random.

A topic with no runner gets one in `lib/runners/<name>.py`. It needs
`LANGUAGE`, `reset(path, book)`, and `run(code)` returning
`(ok, text)`. Add `write(name, text, append=False)` to support `file=`
blocks. A runner for a command-line tool can use `console` as its
language, as `harbor.py` does: each block runs as a shell script in
the state folder, and the runner masks IDs and timings so output stays
stable.

## Send to Kindle

Only when the user asks, run `bin/send <slug>` after building. It saves
a Gmail draft to their Kindle with the book attached. It never sends;
tell the user to send the draft from Gmail.

## Revising a book

Edit the chapters, bump `version` in `book.toml`, and rebuild. The old
file stays in the output folder; tell the user the new file name.
