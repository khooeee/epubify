# Performance Tuning

ClickHouse is fast by default, but the gap between a good and a bad
schema can be 100×. This chapter is a toolkit: how to find what is
slow, and the levers that make it faster. Almost every lever comes
down to one principle: **read less data**.

## Measure first

### What the client tells you

Every query in `clickhouse client` ends with a summary like:

```text
5 rows in set. Elapsed: 0.012 sec.
Processed 57.34 thousand rows, 516.06 KB
(4.78 million rows/s., 43.00 MB/s.)
```

*Processed rows* is the number to watch. If a query that returns 5
rows processes 1 billion, the fix is almost always in the schema or
the filter, not the hardware.

### system.query_log

On a server, every query is logged with its duration, rows and bytes
read, memory used, and much more. Find the heaviest recent queries:

```{.sql .norun}
SELECT
    query_duration_ms,
    read_rows,
    formatReadableSize(read_bytes) AS read,
    formatReadableSize(memory_usage) AS memory,
    substring(query, 1, 80) AS query
FROM system.query_log
WHERE type = 'QueryFinish'
  AND event_time > now() - INTERVAL 1 DAY
ORDER BY read_bytes DESC
LIMIT 10;
```

`normalized_query_hash` groups queries that differ only in literals,
which shows which *kinds* of query cost the most in total.

### EXPLAIN

`EXPLAIN` shows how a query will run:

- `EXPLAIN indexes = 1` — which indexes are used and how many granules
  survive (chapter 4).
- `EXPLAIN ESTIMATE` — estimated rows and marks to read per table.
- `EXPLAIN PIPELINE` — the processors and parallelism.
- `EXPLAIN SYNTAX` / `EXPLAIN QUERY TREE` — the query after rewriting.

```sql
EXPLAIN ESTIMATE
SELECT count()
FROM shop.events
WHERE event_type = 'signup' AND event_time >= '2026-03-01';
```

## Lever 1: the sorting key

The primary index is the most powerful tool you have. If your most
common queries filter on a column that isn't near the front of the
`ORDER BY`, no amount of tuning will compensate. Revisit chapter 4,
and consider a projection (chapter 8) for a second access pattern.

## Lever 2: read fewer columns

Columnar storage only helps if you let it.

- **Never `SELECT *`** in production queries on wide tables.
- Move rarely used, bulky columns (raw payloads, long text) out of hot
  queries.

### PREWHERE

When a query filters on one column but returns many, ClickHouse first
reads only the filter column, finds matching rows, and then reads the
other columns for just those rows. This is **PREWHERE**, and the
optimizer applies it automatically — you saw `Prewhere filter` in the
`EXPLAIN` output of chapter 4. You can write `PREWHERE` explicitly
when you know a better order, but it is rarely necessary.

## Lever 3: data-skipping indexes

A **skip index** stores a small summary per block of granules, letting
ClickHouse skip blocks that cannot match. They help for columns
*correlated* with the sort order, or with values that are rare per
block. Types:

| Type | Summary per block | Good for |
|---|---|---|
| `minmax` | min and max | numbers or dates loosely sorted |
| `set(N)` | up to N distinct values | low-cardinality columns |
| `bloom_filter` | probabilistic set | equality on IDs |
| `ngrambf_v1` | n-gram bloom filter | `LIKE '%text%'` |
| `tokenbf_v1` | token bloom filter | whole-word search |
| `text` | inverted index | full-text search (chapter 13) |

Our table can't find a single user quickly, because `user_id` is not
in the key. A bloom filter can help. On a copy:

```sql
CREATE TABLE shop.events_bf AS shop.events;
INSERT INTO shop.events_bf SELECT * FROM shop.events;

ALTER TABLE shop.events_bf
    ADD INDEX user_bf user_id TYPE bloom_filter(0.01)
    GRANULARITY 1;

ALTER TABLE shop.events_bf MATERIALIZE INDEX user_bf
SETTINGS mutations_sync = 1;
```

`GRANULARITY 1` keeps one summary per granule; `0.01` is the target
false-positive rate.

```sql
EXPLAIN indexes = 1
SELECT count() FROM shop.events_bf WHERE user_id = 42;
```

The primary key can't help (`123/123`), but the skip index cuts the
read to 22 granules. Skip indexes cost space and insert time, and they
only help when matching values cluster. **Test each one with
`EXPLAIN indexes = 1` before keeping it.**

```sql
DROP TABLE shop.events_bf;
```

## Lever 4: compression codecs

By default ClickHouse compresses with LZ4. A **codec** can transform
the data first to make it compress better:

- `Delta` stores differences between values — great for timestamps
  and counters that rise steadily.
- `DoubleDelta` stores differences of differences — for very regular
  series.
- `Gorilla` — for slowly changing floating-point gauges.
- `T64` — strips unused high bits from integers.
- `ZSTD(level)` — stronger, slower general-purpose compression.

Codecs chain, specialised first:

```sql
CREATE TABLE shop.events_codecs
(
    event_type  LowCardinality(String),
    event_time  DateTime('UTC') CODEC(Delta, ZSTD(1)),
    duration_ms UInt32 CODEC(T64, ZSTD(1)),
    user_id     UInt32 CODEC(ZSTD(3))
)
ENGINE = MergeTree
ORDER BY (event_type, event_time);

INSERT INTO shop.events_codecs
SELECT event_type, event_time, duration_ms, user_id
FROM shop.events;

SELECT
    table,
    name AS column,
    formatReadableSize(data_compressed_bytes) AS size
FROM system.columns
WHERE database = 'shop'
  AND table IN ('events', 'events_codecs')
  AND name IN ('event_time', 'duration_ms', 'user_id')
ORDER BY column, table;
```

`event_time` shrinks by more than two thirds: within each event type
it is sorted, so the deltas are small numbers. Even random-looking
columns gain from `ZSTD`. Less data on disk means less to read.

ZSTD costs more CPU to decompress than LZ4. For data that is mostly
cached in memory, LZ4 can be faster; for data read from disk or S3,
stronger compression usually wins.

```sql
DROP TABLE shop.events_codecs;
```

## Lever 5: smarter queries

- **Filter early** and on key columns.
- **Use approximate functions** — `uniq`, `quantile`, `topK` — where
  exact answers aren't needed.
- **Avoid high-cardinality `GROUP BY`** when you can. Grouping by
  `user_id` across billions of rows builds a huge hash table.
- **Prefer `IN` and dictionaries** over joins for lookups (chapter 6).
- **Precompute** with materialized views and projections (chapter 8).
- **Avoid `FINAL` on huge ranges** if an `argMax` query or a
  pre-aggregated table will do.
- **Push functions to constants, not columns.** `WHERE event_time >=
  now() - INTERVAL 1 DAY` uses the index;
  `WHERE toDate(event_time) = today()` can too, but complicated
  expressions over the key column may not.

## Lever 6: settings and resources

The most important query settings:

| Setting | Effect |
|---|---|
| `max_threads` | threads per query; defaults to CPU cores |
| `max_memory_usage` | memory limit per query |
| `max_bytes_ratio_before_external_group_by` | spill `GROUP BY` to disk |
| `max_bytes_ratio_before_external_sort` | spill `ORDER BY` to disk |
| `max_execution_time` | cancel queries that run too long |
| `use_query_cache` | reuse results of identical queries |

A query that fails with `MEMORY_LIMIT_EXCEEDED` can often be fixed by
allowing it to spill to disk rather than by buying more RAM.

### Caches

ClickHouse has several caches that work automatically: the OS page
cache, the mark cache, the uncompressed block cache, and the
**query condition cache**, which remembers which granules failed a
filter. The **query cache** stores whole results and must be enabled
per query:

```{.sql .norun}
SELECT country, count()
FROM shop.events
GROUP BY country
SETTINGS use_query_cache = 1, query_cache_ttl = 300;
```

It suits dashboards that run the same query repeatedly.

## A tuning checklist

1. Find the expensive queries in `system.query_log`.
2. Check `EXPLAIN indexes = 1`. Are granules being skipped?
3. If not, can the sorting key, a projection, or a skip index help?
4. Are you reading columns you don't need?
5. Are the column types as small as they can be? `LowCardinality`?
6. Would codecs shrink the hot columns?
7. Can the query use approximate functions or pre-aggregated data?
8. Only then, look at hardware and settings.

## Summary

- Measure with the client summary, `system.query_log` and `EXPLAIN`.
- Reading fewer rows and fewer bytes is nearly always the fix.
- Levers, in order: sorting key, fewer columns, skip indexes, codecs,
  better queries, settings.
- Validate every index and codec with measurements.

## Exercises

1. Use `EXPLAIN ESTIMATE` to compare a query filtering on
   `event_type` with one filtering on `country`.
2. Which codec would you choose for a `UInt64` counter that only
   increases? For a temperature reading stored as `Float32`?
3. Add a `set(10)` skip index on `device`. Does it skip any granules?
   Why or why not?
4. A dashboard runs the same five queries every 10 seconds. Which
   feature helps most?
