# Appendix B: Exercise Answers {.unnumbered}

Answers that query the sample data were run against the dataset from
chapter 2.

## Chapter 1 {.unnumbered}

1. About 3/200, or 1.5%. A row store reads whole rows, so it reads
   everything.
2. For example: an order-management system with frequent single-row
   updates (parts are immutable, so updates are expensive), and a
   user-profile service doing high-concurrency lookups by an
   arbitrary key (no secondary indexes for point lookups).
3. A column's values share a type and often a small set of values or
   a steady trend, so patterns repeat. A row mixes unrelated types and
   values.

## Chapter 2 {.unnumbered}

1. Filter `numbers()`:

```sql
SELECT groupArray(number) AS evens
FROM numbers(21)
WHERE number % 2 = 0;
```

2. Distinct users:

```sql
SELECT uniqExact(user_id) AS users FROM shop.events;
```

3. Purchases by country:

```sql
SELECT country, count() AS purchases
FROM shop.events
WHERE event_type = 'purchase'
GROUP BY country
ORDER BY purchases DESC
LIMIT 1;
```

4. Column sizes:

```sql
SELECT name, formatReadableSize(data_compressed_bytes) AS size
FROM system.columns
WHERE database = 'shop' AND table = 'events';
```

## Chapter 3 {.unnumbered}

1. `UInt32`. ClickHouse picks the smallest type that fits; one
   million exceeds `UInt16` (65,535) but fits `UInt32`.
2. `LowCardinality(String)` for flexibility, or `Enum8` if you want
   invalid values rejected. Both store a small integer per row.
3. Events per day in the first week:

```sql
SELECT toDate(event_time) AS day, count() AS events
FROM shop.events
WHERE event_time < '2026-01-08'
GROUP BY day
ORDER BY day;
```

4. `arrayFilter`:

```sql
SELECT arrayFilter(x -> x % 2 = 0, [1, 2, 3, 4, 5, 6]) AS evens;
```

## Chapter 4 {.unnumbered}

1. Both key columns together narrow the read to a single granule:

```sql
EXPLAIN indexes = 1
SELECT count()
FROM shop.events
WHERE event_type = 'signup'
  AND event_time >= '2026-03-01'
  AND event_time < '2026-03-02';
```

2. `ORDER BY (service, ts)` — `service` first because it is
   low-cardinality and always filtered. For `trace_id` lookups, add a
   `bloom_filter` skip index or a projection sorted by `trace_id`.
3. Each user gets their own partition, so a table with a million users
   has at least a million parts. Inserts touch many partitions,
   creating many tiny parts, and you hit `Too many parts`.
4. Partition `202603` (March 2026), containing insert blocks 4 to 9,
   merged at least twice (level 2).

## Chapter 5 {.unnumbered}

1. Purchase rate by device:

```sql
SELECT
    device,
    countIf(event_type = 'purchase') AS purchases,
    round(purchases / countIf(event_type = 'view'), 4) AS rate
FROM shop.events
GROUP BY device
ORDER BY device;
```

2. Top spenders and their latest country:

```sql
SELECT
    user_id,
    sum(revenue) AS total,
    argMax(country, event_time) AS last_country
FROM shop.events
GROUP BY user_id
ORDER BY total DESC
LIMIT 3;
```

3. Most viewed page per device:

```sql
SELECT device, url, count() AS views
FROM shop.events
WHERE event_type = 'view'
GROUP BY device, url
ORDER BY device, views DESC
LIMIT 1 BY device;
```

4. Several quantiles at once:

```sql
SELECT
    event_type,
    quantiles(0.5, 0.99)(duration_ms) AS p50_p99
FROM shop.events
GROUP BY event_type
ORDER BY event_type;
```

## Chapter 6 {.unnumbered}

1. With a join:

```sql
SELECT
    multiIf(u.age < 30, '18-29', u.age < 45, '30-44', '45+')
        AS band,
    round(avg(e.revenue), 2) AS avg_revenue
FROM shop.events AS e
INNER JOIN shop.users AS u ON e.user_id = u.user_id
WHERE e.event_type = 'purchase'
GROUP BY band
ORDER BY band;
```

2. With a dictionary:

```sql
CREATE DICTIONARY shop.users_dict
(
    user_id UInt32,
    plan    String,
    age     UInt8
)
PRIMARY KEY user_id
SOURCE(CLICKHOUSE(TABLE 'users' DB 'shop'))
LAYOUT(FLAT())
LIFETIME(MIN 300 MAX 600);

SELECT
    multiIf(age < 30, '18-29',
            age < 45, '30-44', '45+') AS band,
    round(avg(revenue), 2) AS avg_revenue
FROM
(
    SELECT
        dictGet('shop.users_dict', 'age', user_id) AS age,
        revenue
    FROM shop.events
    WHERE event_type = 'purchase'
)
GROUP BY band
ORDER BY band;

DROP DICTIONARY shop.users_dict;
```

3. Users with no `signup` event:

```sql
SELECT count() AS users
FROM shop.users
WHERE toYear(signup_date) = 2025
  AND user_id NOT IN
  (
      SELECT user_id FROM shop.events
      WHERE event_type = 'signup'
  );
```

4. Outer joins fill unmatched columns with the type's default,
   which is `0` for `UInt8`. Set `join_use_nulls = 1`.

## Chapter 7 {.unnumbered}

1. The sorting key is the product's identity, and `updated_at` is the
   version:

```{.sql .quiet}
CREATE TABLE shop.products
(
    id         UInt64,
    name       String,
    price      Decimal(10, 2),
    updated_at DateTime('UTC')
)
ENGINE = ReplacingMergeTree(updated_at)
ORDER BY id;

DROP TABLE shop.products;
```

2. Parts from different inserts may not have merged yet, so the same
   key can appear in several rows.
3. Deduplication only happens within a partition, and a product's
   rows from different months land in different partitions.
4. When you want materialized views to process inserted rows but
   don't need to store the raw rows themselves.

## Chapter 8 {.unnumbered}

1. One possible design:

```{.sql .norun}
CREATE TABLE shop.hourly_device
(
    hour      DateTime('UTC'),
    device    LowCardinality(String),
    purchases UInt64,
    revenue   Decimal(38, 2)
)
ENGINE = SummingMergeTree
ORDER BY (hour, device);

CREATE MATERIALIZED VIEW shop.hourly_device_mv
TO shop.hourly_device AS
SELECT
    toStartOfHour(event_time) AS hour,
    device,
    count() AS purchases,
    sum(revenue) AS revenue
FROM shop.events_live
WHERE event_type = 'purchase'
GROUP BY hour, device;
```

2. Merge the daily `uniq` states per week:

```{.sql .norun}
SELECT toMonday(day) AS week, uniqMerge(users) AS users
FROM shop.daily_stats
GROUP BY week
ORDER BY week;
```

3. A user active on several days would be counted once per day.
4. Nothing. The view only ran when those rows were inserted. Past
   rows keep `free`; only new events get `pro`.

## Chapter 9 {.unnumbered}

1. Export, reload and count:

```sql
INSERT INTO FUNCTION file('/tmp/chbook-users.ndjson',
                          'JSONEachRow')
SELECT * FROM shop.users
SETTINGS engine_file_truncate_on_insert = 1;

CREATE TABLE shop.users_copy AS shop.users;

INSERT INTO shop.users_copy
SELECT * FROM file('/tmp/chbook-users.ndjson', 'JSONEachRow');

SELECT count() AS rows FROM shop.users_copy;

DROP TABLE shop.users_copy;
```

2. Batch on the client (or through a queue such as Kafka), or turn on
   asynchronous inserts. Asynchronous inserts are simpler: no client
   changes beyond a setting.
3. Parquet has no `LowCardinality` type. It has its own dictionary
   encoding, but ClickHouse infers a plain `String`.
4. It must contain the same rows in the same order, so it produces the
   same block hash (or the same `insert_deduplication_token`).

## Chapter 10 {.unnumbered}

1. Run `DELETE FROM shop.events_edit WHERE user_id = 99`, then confirm
   that `SELECT count() FROM shop.events_edit WHERE user_id = 99`
   returns 0.
2. `TTL ts + INTERVAL 7 DAY TO VOLUME 'cold', ts + INTERVAL 90 DAY
   DELETE`.
3. `ALTER TABLE logs DROP PARTITION ...` for each month older than a
   year — or a TTL with `ttl_only_drop_parts = 1`. Both remove whole
   parts without rewriting anything.
4. Every part is physically sorted by the key. Changing it means
   re-sorting and rewriting all data, so you create a new table and
   copy.

## Chapter 11 {.unnumbered}

1. Compare estimates:

```sql
EXPLAIN ESTIMATE
SELECT count() FROM shop.events WHERE country = 'JP';
```

   The `country` filter must read every mark; the `event_type` filter
   reads a small fraction.

2. `Delta` (or `DoubleDelta`) followed by `ZSTD` for the counter;
   `Gorilla` (optionally followed by `ZSTD`) for the temperature.
3. No. Every granule contains all three devices, so the set never
   excludes a granule. Skip indexes help only when values cluster.
4. The query cache (`use_query_cache = 1` with a suitable
   `query_cache_ttl`), or a materialized view if the queries are
   heavy.

## Chapter 12 {.unnumbered}

1. One shard with two replicas, plus a three-node Keeper ensemble
   (which can be small machines).
2. The join runs per shard, so each shard joins only its local
   `users` rows. Use `GLOBAL JOIN`, or make `users` a dictionary or a
   table fully replicated to every shard.
3. Replication copies mistakes too. A `DROP` or bad `DELETE` reaches
   every replica; a backup keeps a point-in-time copy.
4. For example:

```{.sql .norun}
CREATE USER reader IDENTIFIED BY 'another-long-password'
    SETTINGS max_execution_time = 30, readonly = 1;
GRANT SELECT ON shop.* TO reader;
```

## Chapter 13 {.unnumbered}

1. `String`. Each row records its own type for the path.
2. `SELECT count() FROM shop.messages WHERE hasAnyTokens(msg,
   ['cart', 'order'])`.
3. `bonds` (id 4). With `stocks` and `bonds` left, `bonds` points
   slightly more in the direction of the query vector.
4. From the shell:

```{.bash .norun}
clickhouse local -q "
  SELECT * FROM file('/tmp/chbook-sample.csv')
  INTO OUTFILE 'sample.parquet' FORMAT Parquet"
```
