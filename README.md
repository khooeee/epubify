# epubify

Books I write with an agent, and the skill that makes them the way I like.

Each book is Markdown in `books/<slug>/`. The build runs every code
example against the real tool, puts the actual output in the book, draws
its cover, and turns it into an EPUB for my e-reader.

## Use

Start an agent session in this repo and say:

> make me an epub to learn \<topic\>

The `make-epub` skill writes the book. To rebuild one yourself:

```bash
bin/build learn-clickhouse
```

The EPUB lands in `dist/`.

## Send to Kindle

```bash
bin/send learn-clickhouse
```

This saves a Gmail draft to your Kindle with the book attached. Send it
from Gmail yourself. To set it up:

1. In Amazon's [Manage Your Content and Devices](https://www.amazon.com/mycd),
   open Preferences → Personal Document Settings. Add your Gmail address
   to the approved senders and copy your Kindle address.
2. Put the Kindle address in `~/.config/epubify/.env`:

   ```bash
   KINDLE_EMAIL=yourname@kindle.com
   ```

3. Let [gog](https://github.com/openclaw/gogcli) create drafts, but not
   send:

   ```bash
   gog config no-send set you@gmail.com
   gog auth add you@gmail.com --services gmail --gmail-scope=readonly \
     --extra-scopes https://www.googleapis.com/auth/gmail.compose
   ```

## Books

- **Proving Software with Lean 4 Proofs** (`learn-lean`) — twelve
  projects from an undo stack to a three-way merge. The build uses
  the Lean 4.37.0 toolchain through `elan` and saves the accepted
  examples in `.cache/learn-lean/state/Book.lean`. Use
  `bin/build learn-lean --check --fresh` to recheck every proof.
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
- [uv](https://docs.astral.sh/uv/), to draw covers
- [gog](https://github.com/openclaw/gogcli), only to send to Kindle
- Whatever a book's examples run on, such as `clickhouse`, or
  Docker for Harbor

## License

[MIT](LICENSE)
