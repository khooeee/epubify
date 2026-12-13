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
- In every new or revised book, include a short `## Versions {.unnumbered}`
  section in `chapters/00-preface.md`, before chapter 1. Give the
  versions of the main software, runtime, libraries and plugins used
  to test the examples. Include the operating system or drivers when
  they affect the results.
  - If chapters used different setups, say which examples ran on each.
    Flag any examples that went untested.
  - Verify the versions against the actual test runs before finishing
    each edition. A version pin alone doesn't show what ran.
- The book is read on a grayscale e-ink screen, at best. A phone may
  show the cover in color. The pages themselves have no color to use.

## The screen

E-ink has few gray steps and weak midtones, and the page may invert
to a dark ground. What holds up is near-black on the page color.

- Hue never tells two things apart. Name them, or separate them by
  position, shape, or a pattern such as solid, dotted, or hatched.
  Leave cells, words, and status marks uncolored.
- Code is plain monospace. The build turns highlighting off, because
  token colors vanish and leave noisy spans. A solid bar in the
  margin marks code; a dotted bar marks its output.
- A figure is black line art: thick strokes, labels in words, and
  large gaps in lightness. Fills that differ only in hue become one
  gray. No gradient, no color key, no thin gray type.
- A link is the text color, and underlined. Underline is the signal.
- Leave the background the color of the page. A tint is dropped by
  Kindle's conversion and by an inverted page.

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

2. Start the license check below. Settle the title and which sources
   are safe before writing anything.
3. Outline the chapters. Name files so they sort in reading order in
   `books/<slug>/chapters/`: `00-preface.md`, `01-...md`, then
   appendices as `90-...md`. Each file starts with one `#` heading.
   Mark the preface and appendices `{.unnumbered}`. The build puts
   `books/bedtime-series.md` before the preface, so the preface needn't
   explain the series.
4. Check facts that change between versions against current docs
   before writing them. Prefer stable concepts over version trivia.
5. Write each chapter. Keep it to one idea, with the settings above.
6. Draw the cover, as described below.
7. Build and fix every failing example and style violation.
8. Finish the license check. Then report the EPUB's path and anything
   the check left open.

## Links

The build adds these, so write them as plain text:

- `chapter 5`, `chapters 4 and 5`, `chapters 1–5` and `Appendix B` link
  to what they name. Write the number as digits. Headings and code are
  left alone.
- A chapter's exercises link to its answers and back. Title the answers
  appendix `# Appendix B: Answers {.unnumbered}`, with a
  `## Chapter N {.unnumbered}` heading for each chapter.

When a sentence names a chapter some other way, write the link:
`the [next chapter](#chapter-6)`. The ids are `#chapter-6`,
`#chapter-6-exercises`, `#chapter-6-answers` and `#appendix-b`.

A link to a chapter, appendix or answer that doesn't exist fails the
build. The contents page lists only `#` headings. Chapters show their
chapter numbers, with no extra list numbering.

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
stable. Output is plain text: turn the tool's own color off, set
`NO_COLOR=1`, and strip any ANSI that still comes through.

## Cover

Each book has cover art in `books/<slug>/cover.svg`. The build sets
"Bedtime Series" on top, with the title, subtitle and author from
`book.toml`, and renders it. `bin/build <slug> --cover` draws only the
cover; look at the image and fix it until it's good.

- The covers are one bedtime series: a flat night scene with stars, a
  crescent moon, and one strong sky color no other book uses. That
  color only separates the books in a color library. On the device
  the cover is gray.
- Turn the book's central idea into one playful picture. ClickHouse is
  a house of columns with one column lit; Stim's surface code is a
  quilt being mended.
- The canvas is 1600×2560. Keep the top 900 and bottom 200 dark and
  nearly empty for the lettering. Lettering is light on that dark band.
- Draw light forms on a dark ground, with a clear gap in lightness
  between them, so the picture still reads as a small thumbnail. A
  form that is only a different hue disappears.
- Draw no words; the build adds them.
- Draw everything yourself. Look up the logo of the tool, and of any
  other product with its name, and stay clear of both.

## License check

Every book has a `books/<slug>/LICENSES.md` saying what was checked.
Copy the shape of an existing one: verdict, sources, names, wording
overlap, not checked, before publishing.

Before writing:

1. List what the book will draw on: the tool, its docs, blogs, papers,
   other books. Open each one's actual license. Docs often differ from
   the code: ClickHouse's code is Apache 2.0, but its docs are
   CC BY-NC-SA.
2. Read the owner's trademark policy, if there is one, and check the
   title against it. Check for other products with the same name. If a
   policy rules the title out, ask the user before writing.
3. Start `LICENSES.md` with the sources, links and date.

While writing:

- Use sources for facts. Write the words, examples and data yourself,
  whatever the license. Facts and commands are free to use; wording is
  not.
- The books are MIT licensed, like the rest of the repo. Anything
  copied in, such as a figure or dataset, needs a license that allows
  that, which rules out non-commercial and share-alike ones. Follow its
  terms, record it, and credit it in the book.
- No logos. No image, font or dataset without a recorded license.

Before reporting the book done:

1. Download the sources into a temporary folder and run
   `bin/overlap <slug> <source>...`. Read every match. Code, commands
   and stock phrases are fine; rewrite any copied prose and run it
   again.
2. Finish `LICENSES.md` with the result. Say what you could not check
   or open. A page that failed to load is "not checked", never "no
   restriction found".

Redo the parts that changed when a revision adds a source, changes the
title, or the user plans to publish.

### Before publishing

Publishing includes making this repo public. When the user wants to
publish or sell a book, follow the "Before publishing" list in its
`LICENSES.md`, and tell them:

- **KDP:** Amazon requires disclosing AI-generated text, even if it
  was heavily edited ([content
  guidelines](https://kdp.amazon.com/en_US/help/topic/G200672390)).
- **Copyright:** the US Copyright Office says purely AI-generated
  text isn't protected and prompts alone aren't enough, so others may
  be able to copy the book ([Part 2
  report](https://www.copyright.gov/ai/Copyright-and-Artificial-Intelligence-Part-2-Copyrightability-Report.pdf)).
  Registering one means disclosing the AI text.
- **License:** MIT lets anyone copy, change and resell the book, as
  long as they keep the notice. The EPUB doesn't carry that notice yet.

This is diligence, not legal advice. Say so.

## Send to Kindle

Only when the user asks, run `bin/send <slug>` after building. It saves
a Gmail draft to their Kindle with the book attached. It never sends;
tell the user to send the draft from Gmail.

## Revising a book

Edit the chapters, bump `version` in `book.toml`, and rebuild. The old
file stays in the output folder; tell the user the new file name.
