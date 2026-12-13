# License check: Learn Anneal

Checked 2026-12-13, version 1. Not legal advice.

**Verdict:** no issues found for personal use. To publish, say which
Anneal this is and that the book is not affiliated with Google.

## Sources

| Source | License | Use |
|---|---|---|
| [Anneal](https://github.com/google/anneal) (`google/anneal`), with [anneal.rs](https://anneal.rs/) and its docs | Apache-2.0, BSD-3-Clause, or MIT, at your option | facts; the examples run the released tool |
| [Lean 4](https://github.com/leanprover/lean4) and its libraries | Apache-2.0 | facts about the kernel and `Init.*` modules |
| [pandoc](https://github.com/jgm/pandoc/blob/main/COPYRIGHT) EPUB template | GPL or BSD 3-clause, our choice | in the EPUB |

The book's example files are its own. They follow the shape of the
starter files `cargo anneal init --standalone` writes and the bundled
`cargo anneal skill --example` output, but drop the upstream license
headers and shorten nothing else that matters. The unsafe example in
chapter 10 is the bundled `--example --profile v2` fixture with its
header removed. No source file is copied in.

The cover art is original. Its lettering is drawn into the image with
Iowan Old Style, a macOS font; the book includes no font files.
There are no other images.

## Names

- **Anneal**, the Google formal verifier for Rust. No trademark or
  brand policy found: the repository, the site and the docs do not
  mention one, and Apache-2.0 grants no trademark rights. "Anneal"
  is also an ordinary English word and the name of an unrelated Ruby
  gem and Python package; none of those are verification tools for
  Rust, so a reader is unlikely to confuse them.
- **Lean 4**, **MIR**, **rustc**: names of the underlying tools,
  used to name their subjects.

"Learn Anneal" names the book's subject, so it is probably fine.

## Wording overlap

`bin/overlap learn-anneal /tmp/anneal-src` (the cloned repository at
the revision read for this book), 486 source files:

- One attributed quotation: chapter 11 quotes Anneal's own trust
  guarantee sentence from `THREAT_MODEL.md`, marked as the project's
  words. Short and attributed; fine for personal use.
- The remaining matches are command lines, JSON keys, and Lean
  identifiers that must match the tool to work (`--manifest-path`,
  `noncomputable def specs`, caveat wording echoed from verifier
  output). No prose passages are copied.

## Not checked

- Google's general trademark guidance beyond the repository itself.
- USPTO records directly; only a web search.
- The Lean 4 repository's own docs, read only through Anneal's usage
  of them.

## Before publishing

- Use a subtitle or cover line that says "the formal verifier for
  Rust".
- Add: "An independent guide to Anneal, the formal verifier for Rust
  from Google. Not affiliated with Google."
- No Anneal or Google logo.
- See "Before publishing" in the make-epub skill.
