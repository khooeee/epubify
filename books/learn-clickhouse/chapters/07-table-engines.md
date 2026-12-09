# Specialised Engines

Plain `MergeTree` keeps every row you insert. Its relatives do extra
work **during merges**: removing duplicates, summing rows, or
combining partial aggregates. This chapter covers those engines, the
`FINAL` keyword, and the other engine families you will meet.

## The golden rule of merge-time engines

All engines in this chapter transform data *when parts merge*. Merges
happen in the background, at an unknown time, and may never combine
every part. So at query time, **you may still see rows that have not
been merged yet**. Every pattern below is about handling that
correctly.

## ReplacingMergeTree: keep the latest version

`ReplacingMergeTree` keeps one row per sorting key, discarding the
others during merges. Give it a *version* column and it keeps the
row with the highest version. This is the standard way to store
mutable entities, such as user profiles synced from PostgreSQL.

```sql
CREATE TABLE shop.profiles
(
    user_id    UInt32,
    email      String,
    plan       LowCardinality(String),
    updated_at DateTime('UTC'),
    is_deleted UInt8
)
ENGINE = ReplacingMergeTree(updated_at, is_deleted)
ORDER BY user_id;

INSERT INTO shop.profiles VALUES
    (1, 'ana@example.com', 'free', '2026-01-01 00:00:00', 0),
    (2, 'ben@example.com', 'free', '2026-01-01 00:00:00', 0);

INSERT INTO shop.profiles VALUES
    (1, 'ana@example.com', 'pro',  '2026-02-01 00:00:00', 0),
    (2, 'ben@example.com', 'free', '2026-02-01 00:00:00', 1);
```

User 1 upgraded to `pro`; user 2 was deleted, marked by the optional
`is_deleted` column. Before a merge, all four rows are visible:

```sql
SELECT user_id, plan, updated_at, is_deleted
FROM shop.profiles
ORDER BY user_id, updated_at;
```

### Reading correct results

There are three ways to get one row per key.

**1. `FINAL`** asks ClickHouse to apply the merge logic at query
time:

```sql
SELECT user_id, plan, updated_at
FROM shop.profiles FINAL;
```

`FINAL` used to be slow. Modern versions run it in parallel and only
do the extra work for parts that overlap, so it is often fine. Measure
before you rule it out.

**2. `argMax`** picks the latest value per key yourself:

```sql
SELECT
    user_id,
    argMax(plan, updated_at) AS plan,
    argMax(is_deleted, updated_at) AS deleted
FROM shop.profiles
GROUP BY user_id
HAVING deleted = 0;
```

**3. Accept approximate results** when a small number of duplicates
doesn't matter, as for dashboards over billions of rows.

Never rely on `OPTIMIZE ... FINAL` in application code to "clean up"
before reading. It rewrites data and is expensive.

### Key design for ReplacingMergeTree

Deduplication uses the **sorting key**, and only within a partition.
Rows with the same key in different partitions are never merged. So:

- The sorting key must be exactly the entity's identity.
- Use `PRIMARY KEY` as a prefix if you want extra columns in
  `ORDER BY` for compression.
- Partition by something that never changes for a row, or not at
  all.

## CoalescingMergeTree: fill in the blanks

`CoalescingMergeTree`, a newer engine, keeps one row per key but takes,
for each column, the latest **non-NULL** value. It suits records
assembled from several partial updates, such as device state from
different sensors:

```sql
CREATE TABLE shop.device_state
(
    device_id  UInt32,
    firmware   Nullable(String),
    battery    Nullable(UInt8)
)
ENGINE = CoalescingMergeTree
ORDER BY device_id;

INSERT INTO shop.device_state VALUES (1, 'v2.1', NULL);
INSERT INTO shop.device_state VALUES (1, NULL, 87);

SELECT * FROM shop.device_state FINAL;
```

## SummingMergeTree: running totals

`SummingMergeTree` adds up numeric columns for rows with the same
sorting key. It is a simple way to maintain pre-aggregated counters:

```sql
CREATE TABLE shop.daily_totals
(
    day     Date,
    country LowCardinality(String),
    views   UInt64,
    revenue Decimal(18, 2)
)
ENGINE = SummingMergeTree
ORDER BY (day, country);

INSERT INTO shop.daily_totals
VALUES ('2026-01-01', 'US', 10, 1.50);
INSERT INTO shop.daily_totals
VALUES ('2026-01-01', 'US', 5, 2.00);
```

Because merges may not have happened, **always aggregate again** when
reading:

```sql
SELECT
    day, country, sum(views) AS views, sum(revenue) AS revenue
FROM shop.daily_totals
GROUP BY day, country;
```

This query is correct whether or not the parts have merged. The
engine just makes the table smaller over time.

## AggregatingMergeTree: any aggregate

`SummingMergeTree` only sums. `AggregatingMergeTree` can maintain *any*
aggregate — distinct counts, quantiles, averages — by storing partial
**aggregate states** in columns of type `AggregateFunction`. It is the
engine behind most materialized views, and chapter 8 covers it in
full.

## CollapsingMergeTree

`CollapsingMergeTree(sign)` handles changes by inserting a row with
`sign = -1` to cancel an old row and a row with `sign = 1` for the new
state. Pairs cancel out during merges. `VersionedCollapsingMergeTree`
adds a version so rows can arrive out of order. These engines are
efficient but awkward to use. Most new designs use
`ReplacingMergeTree` instead.

```sql
DROP TABLE shop.profiles;
DROP TABLE shop.device_state;
DROP TABLE shop.daily_totals;
```

## Other engine families

Not every table needs MergeTree.

### Simple engines

- **`Memory`** — keeps data in RAM; lost on restart. Good for small
  temporary data.
- **`Null`** — discards everything written to it. Sounds useless, but
  it is the classic source for materialized views that should store
  only transformed data (chapter 8).
- **`Log`, `TinyLog`, `StripeLog`** — simple append-only storage for
  small tables. Rarely needed now.
- **`Buffer`** — holds inserts in memory and flushes them to another
  table in batches. Asynchronous inserts (chapter 9) usually do this
  job better.
- **`Merge`** — reads from many tables matching a name pattern as if
  they were one.
- **`Dictionary`** — exposes a dictionary as a table.

### Integration engines

These read from and write to external systems. They store no data in
ClickHouse; every query goes to the source.

```{.sql .norun}
-- Illustrative: a PostgreSQL table seen from ClickHouse
CREATE TABLE pg_orders
(
    id    UInt64,
    total Decimal(10, 2)
)
ENGINE = PostgreSQL(
    'pg-host:5432', 'shopdb', 'orders', 'reader', 'secret');

-- Illustrative: Parquet files in object storage
CREATE TABLE s3_logs
ENGINE = S3(
    'https://my-bucket.s3.amazonaws.com/logs/*.parquet',
    'Parquet');
```

There are engines for `MySQL`, `MongoDB`, `Redis`, `Kafka`, `S3`,
`AzureBlobStorage`, `HDFS`, `URL`, `File`, Iceberg and Delta Lake
tables, and more. Each also has a matching *table function* for
one-off queries, such as `postgresql(...)` and `s3(...)`.

Whole databases can be mirrored too: `CREATE DATABASE pg ENGINE =
PostgreSQL(...)` exposes every table in a PostgreSQL database.

### Distributed

The `Distributed` engine spreads a table across the shards of a
cluster. Chapter 12 covers it.

## Summary

- `Replacing`, `Coalescing`, `Summing`, `Aggregating` and `Collapsing`
  MergeTree engines transform data during background merges.
- Merges are eventual, so queries must handle unmerged rows: use
  `FINAL`, `argMax`, or re-aggregate.
- `ReplacingMergeTree` with a version column is the go-to pattern for
  mutable entities.
- Integration engines and table functions query external systems in
  place.

## Exercises

1. Design a `ReplacingMergeTree` table for products synced from an
   online store, where each product has an `id`, `name`, `price` and
   `updated_at`. What is the sorting key?
2. Why must you still use `sum()` when reading from a
   `SummingMergeTree`?
3. A `ReplacingMergeTree` table is partitioned by
   `toYYYYMM(updated_at)`. Why will duplicates never be removed for
   entities updated in different months?
4. When would you use the `Null` engine?
