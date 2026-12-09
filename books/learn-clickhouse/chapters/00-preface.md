# Preface {.unnumbered}

This book teaches ClickHouse from zero to production-ready. It is
written for engineers who know SQL and want to understand *why*
ClickHouse is fast, how to model data for it, and how to avoid the
mistakes that make it slow.

## How the book is organised {.unnumbered}

1. **Foundations** (chapters 1–4): what ClickHouse is, how to run it,
   its type system, and the MergeTree engine that everything else is
   built on.
2. **Working with data** (chapters 5–10): ClickHouse SQL, joins and
   dictionaries, specialised engines, materialized views, ingestion,
   and changing data after it lands.
3. **Running it well** (chapters 11–13): performance tuning, scaling
   and operations, and newer features such as JSON, full-text and
   vector search.

Each chapter ends with a short summary and exercises. Answers are in
Appendix B.

## Following along {.unnumbered}

Every runnable example was tested against **ClickHouse 26.11** using
`clickhouse local`. You need nothing more than a laptop. Chapter 2
shows how to install ClickHouse and build the sample dataset used
throughout the book: one million synthetic web-analytics events and
fifty thousand users.

The dataset is generated with hash functions rather than random
numbers, so your results will match the ones printed here.

Code is shown like this, followed by its real output:

```sql
SELECT 'hello, ClickHouse' AS greeting;
```

Some examples need a cluster, cloud storage or Kafka. Those are
marked *illustrative*, have no output, and are not meant to run on
a laptop.

## A note on versions {.unnumbered}

ClickHouse ships a release every month and moves quickly. Core
concepts — columnar storage, MergeTree, sorting keys, materialized
views — have been stable for years. Newer features (the JSON type,
lightweight updates, text and vector indexes) change faster. When a
detail matters, check `SELECT version()` and the official docs at
<https://clickhouse.com/docs>.
