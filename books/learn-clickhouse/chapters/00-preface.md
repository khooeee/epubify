# Preface {.unnumbered}

ClickHouse is a database for big questions. It can add up a billion
rows in about the time it takes to turn a page. This book explains how
it does that, and what it asks of you in return.

You only need a little SQL, enough to read a `SELECT` with a
`GROUP BY`. You don't need to have run a database before.

## The shop {.unnumbered}

The whole book follows one small online shop. It sells things for a
good night's sleep: pillows, blankets, lamps, clocks, socks and tea.

Whenever somebody looks at a page, searches, fills a basket or buys
something, the shop writes down one row. By chapter 2 there are a
million of them. The questions get harder as the book goes on, and the
shop gets bigger.

The shop isn't real, and neither are its customers. One of them,
customer 7, will turn up often. They tend to visit at night.

## How the book is organised {.unnumbered}

1. **How it works** (chapters 1–5): columns, types, parts, and the
   index that makes everything fast.
2. **Asking questions** (chapters 6–8): counting, following people
   through time, and joining tables.
3. **Keeping data in order** (chapters 9–12): loading it, tidying it,
   preparing answers early, and changing your mind.
4. **Growing up** (chapters 13–16): making slow things fast, using
   many machines, staying safe, and handling messier data.

Each chapter ends with a summary and a few questions to think about.
The answers are in Appendix B.

## Versions {.unnumbered}

Every result in this book is real. The examples were run on
**ClickHouse 26.11** when the book was built, and the output was
copied straight in. A few examples need several servers, or somebody
else's storage. Those show code with no output.

ClickHouse releases a new version every month. The ideas in the first
half of this book have been steady for years. Newer features, mostly
in chapters 12 and 16, change faster.
