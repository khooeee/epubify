# epubify

Books I write with an agent, and the skill that makes them the way I like.

Each book is Markdown in `books/<slug>/`. The build runs every code
example against the real tool, puts the actual output in the book, and
turns it into an EPUB for my e-reader.

## Use

Start an agent session in this repo and say:

> make me an epub to learn \<topic\>

The `make-epub` skill writes the book. To rebuild one yourself:

```bash
bin/build learn-clickhouse
```

The EPUB lands in `dist/`.

## Books

- **Learn ClickHouse** (`learn-clickhouse`) — from first query to
  production, tested on ClickHouse 26.11.
- **Learn Harbor** (`learn-harbor`) — evaluating AI agents in
  sandboxes, from first task to your own benchmark, tested on Harbor
  0.28.0. Its examples need Docker running and `uv`; the build
  installs its own pinned Harbor.
- **Learn Stim** (`learn-stim`) — quantum error correction from zero,
  tested on Stim 1.16.0.

## Requirements

- Python 3.11 or later
- [pandoc](https://pandoc.org)
- Whatever a book's examples run on, such as `clickhouse`, or
  Docker and [uv](https://docs.astral.sh/uv/) for Harbor, or uv for
  Python books
