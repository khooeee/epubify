# Why ClickHouse

ClickHouse is an open-source, column-oriented database built for
analytics. It answers questions like "revenue by country per day for
the last 90 days" over billions of rows in well under a second, on
modest hardware.

It started at Yandex in 2009 to power Yandex.Metrica, a web analytics
product that had to aggregate tens of billions of events per day in
real time. It was open-sourced in 2016 under the Apache 2.0 licence.
ClickHouse, Inc. now develops it and runs ClickHouse Cloud.

## OLTP versus OLAP

Databases fall into two broad camps.

**OLTP** (online transaction processing) databases such as PostgreSQL
and MySQL serve applications. A typical query touches a handful of
rows: "fetch order 42", "update this user's email". They optimise
for many small reads and writes, strict transactions, and row-level
locking.

**OLAP** (online analytical processing) databases serve analysts and
dashboards. A typical query scans millions of rows but only a few
columns: "average session length by device last month". They
optimise for scanning and aggregating large amounts of data quickly.

ClickHouse is firmly OLAP. It can ingest millions of rows per second
and scan billions of rows per second, but it is not the right place
to store a shopping cart that changes on every click.

## Where the speed comes from

ClickHouse is fast for a few reinforcing reasons. Understanding them
will guide almost every design decision in this book.

### 1. Columnar storage

A row store keeps all of a row's values together on disk:

```text
[1, 2026-01-01, US, desktop, 120] [2, 2026-01-01, DE, mobile, 80] ...
```

A column store keeps each column's values together:

```text
id:      [1, 2, 3, ...]
date:    [2026-01-01, 2026-01-01, 2026-01-02, ...]
country: [US, DE, US, ...]
device:  [desktop, mobile, mobile, ...]
ms:      [120, 80, 95, ...]
```

If a query only needs `country` and `ms`, a column store reads only
those two files. On a wide table with 100 columns, that can mean
reading 2% of the data instead of 100%.

### 2. Compression

Values in one column are similar to each other: the same few country
codes, timestamps that increase steadily, small integers. Similar
data compresses extremely well. Compression ratios of 5–20× are
normal. Less data on disk means less I/O, and I/O is usually the
bottleneck.

### 3. Vectorised execution

ClickHouse processes data in *blocks* of thousands of values at a
time rather than one row at a time. Tight loops over arrays of
numbers let the CPU use SIMD instructions and keep caches warm. The
per-row overhead of interpreting a query almost disappears.

### 4. Sorted data and a sparse index

Every MergeTree table is physically sorted by a key you choose. A
small *sparse* index records the key value at every 8,192nd row. To
answer `WHERE country = 'US'`, ClickHouse uses the index to skip
blocks that cannot contain matches, then scans only what is left.
Chapter 4 covers this in depth; it is the single most important
concept in ClickHouse.

### 5. Parallelism everywhere

A single query is split across all CPU cores, and in a cluster across
all servers. ClickHouse makes it easy to throw hardware at a query.

## Trade-offs

Speed comes at a price. ClickHouse is a poor fit when you need:

- **Frequent single-row updates or deletes.** They are possible
  (chapter 10) but are far more expensive than in an OLTP database.
- **Point lookups by an arbitrary key at high concurrency.** Fetching
  one row by a key that is not the sorting key means scanning.
- **Multi-statement transactions.** ClickHouse does not offer
  general-purpose ACID transactions across tables.
- **Many tiny inserts.** Each insert creates files on disk. Inserting
  one row at a time, thousands of times per second, will hurt
  (chapter 9).
- **Heavily normalised schemas with many joins.** Joins work and keep
  improving, but ClickHouse rewards denormalised, wide tables.

A common architecture pairs the two: PostgreSQL or MySQL runs the
application, and changes stream into ClickHouse for analytics.

## Typical use cases

- Product and web analytics (events, sessions, funnels)
- Observability: logs, metrics and traces
- Real-time dashboards and user-facing analytics
- Ad tech, fraud detection and security analytics
- Financial and IoT time series
- Data warehousing and ad-hoc exploration
- Querying files in place (Parquet, CSV, JSON) with
  `clickhouse local`

## Summary

- ClickHouse is a columnar OLAP database designed for fast scans and
  aggregations over very large datasets.
- Its speed comes from columnar storage, compression, vectorised
  execution, sorted data with a sparse index, and parallelism.
- It is not a replacement for a transactional database. Use it
  alongside one.

## Exercises

1. A table has 200 columns and 1 billion rows. A query reads 3
   columns. Roughly what fraction of the table's data does a column
   store need to read, compared with a row store?
2. Name two workloads that are a poor fit for ClickHouse and say why.
3. Why do values in a single column compress better than values in a
   single row?
