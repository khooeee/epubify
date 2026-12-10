# License check: Learn Harbor

Checked 2026-12-09, version 1. Not legal advice.

**Verdict:** no issues found for personal use. To publish, make clear
which Harbor this is.

## Sources

| Source | License | Use |
|---|---|---|
| [Harbor](https://github.com/harbor-framework/harbor/blob/main/LICENSE), with its docs | Apache 2.0 | runs the examples; facts |
| [pandoc](https://github.com/jgm/pandoc/blob/main/COPYRIGHT) EPUB template | GPL or BSD 3-clause, our choice | in the EPUB |

The docs site's source is in the Harbor repo, so the Apache license
covers it. Some bundled benchmark adapters have licenses of their own;
the book uses none of them.

Every task, agent, log and dataset in the book is its own. It copies
nothing from Harbor Hub.

The cover art is original. Its lettering is drawn into the image with
Iowan Old Style, a macOS font; the book includes no font files.
There are no other images.

## Names

- **Harbor, the agent framework.** No trademark or brand policy found:
  the likely pages on harborframework.com and docs.harborframework.com
  return 404. The [Hub terms](https://hub.harborframework.com/terms)
  (July 10, 2026, HarborCo Inc.) don't mention trademarks. Apache 2.0
  itself grants no trademark rights.
- **Harbor, the container registry.** A different product. The Linux
  Foundation lists [Harbor™](https://www.linuxfoundation.org/legal/trademarks)
  as in use or pending, not registered. Its
  [usage rules](https://www.linuxfoundation.org/legal/trademark-usage)
  bar marks in product names but allow "fair use of word marks to make
  true factual statements".
- **Other Harbors.** Unrelated companies have software marks on the
  name, some registered. None found under HarborCo.

"Learn Harbor" names the book's subject, so it is probably fine. The
real risk is a reader taking it for a book on the container registry.
That Harbor's logo is a lighthouse, so the cover has no lighthouse or
shipping containers.

## Wording overlap

`bin/overlap` against `harbor-framework/harbor` (`c8fa3b9`) and
`harbor-framework/harbor-cookbook` (`2700bb2`), 2,935 files:

- 6 runs of 9 or more identical words. The longest is 18, a
  boilerplate test script. The only prose one is Harbor's tagline,
  "any agent with any model on any task in any sandbox" (chapter 1).
- 4 sentences at least 60% alike. Each states a file path, flag or
  format name.

No copied passages.

## Not checked

- Whether the macOS license allows Iowan Old Style on a published
  cover.
- Harbor Hub's acceptable use page.
- USPTO records directly; only a web search.

## Before publishing

- Use a subtitle or cover line that says "the AI agent evaluation
  framework".
- Add: "An independent guide to Harbor, the AI agent evaluation
  framework. Not affiliated with HarborCo Inc., Laude Institute, or the
  Harbor container registry."
- No Harbor logo.
- See "Before publishing" in the make-epub skill.
