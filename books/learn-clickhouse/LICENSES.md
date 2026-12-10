# License check: Learn ClickHouse

Checked 2026-12-09, version 2. Not legal advice.

**Verdict:** no issues found for personal use. To publish, add the
trademark notice below.

## Sources

| Source | License | Use |
|---|---|---|
| [ClickHouse](https://github.com/ClickHouse/ClickHouse/blob/master/LICENSE) | Apache 2.0 | runs the examples |
| [ClickHouse docs](https://github.com/ClickHouse/clickhouse-docs/blob/main/LICENSE) | CC BY-NC-SA 4.0 | facts only |
| [pandoc](https://github.com/jgm/pandoc/blob/main/COPYRIGHT) EPUB template | GPL or BSD 3-clause, our choice | in the EPUB |

The docs license bars commercial use and makes copies carry the same
license, so text pasted from them can't go in an MIT book. Keep them to
facts. The `docs/` folder in the ClickHouse repo has this license too,
not Apache.

The sample data is synthetic and made by the book.

The cover art is original. Its lettering is drawn into the image with
Iowan Old Style, a macOS font; the book includes no font files.
There are no other images.

## Names

ClickHouse's [trademark policy](https://clickhouse.com/legal/trademark-policy)
(version 2.0, October 5, 2026):

- Bars the mark as part of "your own trademark, service mark, domain
  name, corporate name, trade name, product name or service name".
- Doesn't mention books. Training must make clear it isn't from
  ClickHouse.
- Asks for ® on the first or most prominent mention, and a notice.

"Learn ClickHouse" names the book's subject, so it is probably fine,
but the policy doesn't say so.

The cover shows a house of windows with one column lit yellow.
ClickHouse's logo is four yellow bars and a small block; the cover
doesn't copy it.

## Wording overlap

`bin/overlap` against the docs in `ClickHouse/ClickHouse` (`30a2e384`)
and `ClickHouse/clickhouse-docs` (`8903628`), 30,386 files:

- 18 runs of 9 or more identical words. The longest is 13. Most are
  SQL; the rest are stock phrases and one server error message.
- No sentences at least 60% alike.

No copied passages.

## Not checked

- Whether the macOS license allows Iowan Old Style on a published
  cover.
- ClickHouse's blog, talks and third-party books.
- Whether the trademark owner objects to the title.

## Before publishing

- Add: "ClickHouse is a registered trademark of ClickHouse, Inc.
  https://clickhouse.com. This book is not affiliated with or endorsed
  by ClickHouse, Inc."
- Use ® on the title page.
- No ClickHouse logo, and no domain with the name in it.
- To be sure of the title, ask trademarks@clickhouse.com.
- See "Before publishing" in the make-epub skill.
