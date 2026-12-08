# The MergeTree Engine

Every table in ClickHouse has an *engine* that decides how its data is
stored. `MergeTree` and its relatives are the engines you will use for
almost all real data. If you understand MergeTree, you understand most
of what makes ClickHouse fast or slow.

## Parts: immutable chunks of data

Every `INSERT` into a MergeTree table writes a new **part**: a
directory on disk holding the inserted rows, sorted by the table's
`ORDER BY` key. Parts are never modified after they are written.

Our events table received a single large insert, so it has one part:

```sql
SELECT name, rows, marks, part_type
FROM system.parts
WHERE database = 'shop' AND table = 'events' AND active;
```

A part name such as `all_1_1_0` reads as
*partition*\_*min block*\_*max block*\_*level*:

- `all` — the partition. Tables without `PARTITION BY` have one.
- `1_1` — the range of insert blocks the part contains.
- `0` — how many times it has been merged.

### Merges

Many inserts mean many parts. In the background, ClickHouse
**merges** small parts into bigger ones, much like a log-structured
merge tree — hence the name. Merging keeps the number of parts small
so queries don't have to open thousands of files.

Watch it happen on a small table:

```sql
CREATE TABLE shop.merge_demo (id UInt32, v String)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO shop.merge_demo VALUES (1, 'a');
INSERT INTO shop.merge_demo VALUES (2, 'b');
INSERT INTO shop.merge_demo VALUES (1, 'c');

SELECT name, rows, level
FROM system.parts
WHERE table = 'merge_demo' AND active;
```

Three inserts made three parts. `OPTIMIZE ... FINAL` forces a merge
right away:

```sql
OPTIMIZE TABLE shop.merge_demo FINAL;

SELECT name, rows, level
FROM system.parts
WHERE table = 'merge_demo' AND active;
```

The new part `all_1_3_1` covers blocks 1 to 3 at level 1. The old
parts become inactive and are deleted a few minutes later.

In production you rarely need `OPTIMIZE`. Merges happen on their own,
and forcing them rewrites data for no benefit.

Notice that the table happily holds two rows with `id = 1`:

```sql
SELECT * FROM shop.merge_demo ORDER BY id;
```

**The sorting key is not a uniqueness constraint.** ClickHouse never
checks for duplicates on insert. Chapter 7 shows engines that remove
duplicates during merges.

```sql
DROP TABLE shop.merge_demo;
```

## Inside a part

A part stores each column in its own file (or, for small parts, all
columns in one file — the `Compact` format). Next to the data are:

- `primary.idx` — the sparse primary index.
- `.mrk` files — *marks*, which map index entries to positions in
  each column file.
- `checksums.txt`, `columns.txt`, `count.txt` and friends.

Rows in a part are grouped into **granules** of 8,192 rows. A granule
is the smallest unit ClickHouse reads. Our part has 1,000,000 rows,
so it has 123 granules and 124 marks (one extra marks the end).

Granule size is set by the `index_granularity` table setting. ClickHouse
also caps a granule at about 10 MB (`index_granularity_bytes`), so
tables with very wide rows get smaller granules.

## The sparse primary index

For each granule, the primary index stores the sorting key of its
first row. Because it has one entry per 8,192 rows rather than one
per row, it is tiny — a billion-row table has about 122,000 entries —
and always kept in memory.

To answer a query, ClickHouse:

1. Uses the index to find which granules *might* contain matching
   rows.
2. Reads only those granules, using the marks to seek into each
   column file.
3. Filters the rows it read.

`EXPLAIN indexes = 1` shows step 1. Our table is sorted by
`(event_type, event_time)`, so a filter on `event_type` is cheap:

```sql
EXPLAIN indexes = 1
SELECT sum(revenue)
FROM shop.events
WHERE event_type = 'purchase';
```

The key line is `Granules: 7/123`. ClickHouse reads 7 granules — about
57,000 rows — instead of a million.

A filter on `country`, which is not in the key, reads everything:

```sql
EXPLAIN indexes = 1
SELECT sum(revenue)
FROM shop.events
WHERE country = 'JP';
```

What about the *second* key column on its own?

```sql
EXPLAIN indexes = 1
SELECT count()
FROM shop.events
WHERE event_time >= '2026-03-01'
  AND event_time < '2026-03-02';
```

It still skips most granules. Because `event_type` has only four
values, the data is four sorted runs of `event_time`, and ClickHouse's
*generic exclusion search* can skip within each run. Had the first key
column been `user_id`, with 50,000 values, this trick would barely
help.

## Choosing the sorting key

The `ORDER BY` key is the most important decision you make for a
table. You cannot change it without rewriting the table. Guidelines:

1. **Put the columns you filter on most in the key.** Look at your
   real queries' `WHERE` clauses.
2. **Order them from low to high cardinality.** Low-cardinality
   columns first create long runs of equal values, which helps both
   skipping and compression.
3. **Usually put time last, or near last**, rounded if needed:
   `(tenant_id, event_type, toStartOfHour(ts))`.
4. **Keep it short.** Three to five columns is typical. Each extra
   column adds less.

### The key also drives compression

Sorted data compresses better because similar values sit together.
Here are three copies of the events table: our original, one sorted by
`(user_id, event_time)`, and one with no sorting at all.

```{.sql .quiet}
CREATE TABLE shop.events_by_user AS shop.events
ENGINE = MergeTree
ORDER BY (user_id, event_time);

INSERT INTO shop.events_by_user SELECT * FROM shop.events;

CREATE TABLE shop.events_unsorted AS shop.events
ENGINE = MergeTree
ORDER BY tuple();

INSERT INTO shop.events_unsorted
SELECT * FROM shop.events
ORDER BY cityHash64(user_id, duration_ms);
```

`CREATE TABLE new AS old` copies the columns of an existing table.

```sql
SELECT
    table,
    name AS column,
    formatReadableSize(data_compressed_bytes) AS size
FROM system.columns
WHERE database = 'shop'
  AND table LIKE 'events%'
  AND name IN ('event_type', 'user_id')
ORDER BY column, table;
```

Each column compresses best in the table where it leads the sort. The
first key column almost vanishes: four distinct values in long runs.

```sql
DROP TABLE shop.events_by_user;
DROP TABLE shop.events_unsorted;
```

### ORDER BY versus PRIMARY KEY

By default the primary key equals the sorting key. You can make the
primary key a *prefix* of the sorting key:

```{.sql .norun}
CREATE TABLE t (...)
ENGINE = MergeTree
PRIMARY KEY (tenant_id, event_type)
ORDER BY (tenant_id, event_type, event_time, user_id);
```

The data is sorted by all four columns, which helps compression, but
only the first two are kept in the in-memory index. This is useful for
very large tables and for engines that use the sorting key to
deduplicate (chapter 7).

## Partitions

`PARTITION BY` splits a table into independent groups of parts. Parts
from different partitions are never merged together.

```sql
CREATE TABLE shop.events_monthly AS shop.events
ENGINE = MergeTree
PARTITION BY toYYYYMM(event_time)
ORDER BY (event_type, event_time);

INSERT INTO shop.events_monthly SELECT * FROM shop.events;

SELECT partition, count() AS parts, sum(rows) AS rows
FROM system.parts
WHERE table = 'events_monthly' AND active
GROUP BY partition
ORDER BY partition;
```

Partitions are mainly a **data management** tool. You can drop,
detach, move or replace a whole partition instantly:

```{.sql .norun}
ALTER TABLE shop.events_monthly DROP PARTITION 202601;
```

That is far cheaper than `DELETE WHERE event_time < ...`. Partitions
also let ClickHouse skip whole partitions when a query filters on the
partition column, but the primary index usually does that job well
already.

**Don't over-partition.** Each partition multiplies the number of
parts. Partitioning by day for years, or by user ID, creates thousands
of partitions and leads to the dreaded `Too many parts` error. Monthly
partitions are a sensible default; many tables need none at all.

```sql
DROP TABLE shop.events_monthly;
```

## Summary

- Every insert creates an immutable, sorted **part**. Background
  **merges** combine parts.
- Data is read in **granules** of 8,192 rows.
- The **sparse primary index** stores one key per granule and lets
  ClickHouse skip granules that cannot match.
- The `ORDER BY` key determines both query speed and compression.
  Choose it from your most common filters, low cardinality first.
- The sorting key does not enforce uniqueness.
- Use `PARTITION BY` for data lifecycle, sparingly.

## Exercises

1. Run `EXPLAIN indexes = 1` for a query filtering on both
   `event_type = 'signup'` and a one-day `event_time` range. How many
   granules are read?
2. A logs table is queried mostly by `service` (40 values) and a time
   range, and sometimes by `trace_id`. Propose an `ORDER BY`.
3. Why is `PARTITION BY user_id` a bad idea?
4. What does the part name `202603_4_9_2` tell you?
