# Materialized Views and Projections

The fastest query is one that has already been answered. ClickHouse
offers three ways to precompute results: **incremental materialized
views**, **refreshable materialized views**, and **projections**.
Used well, they turn a scan of billions of rows into a read of
thousands.

## Incremental materialized views

In most databases, a materialized view is a stored query result that
you refresh. ClickHouse's classic materialized view is different: it
is an **insert trigger**.

- It has a `SELECT` that reads from a source table.
- Every time a block of rows is inserted into the source, the
  `SELECT` runs **on just that block**.
- The result is inserted into a target table.

The view never rescans the source. Its cost is paid once per insert,
spread over time, and queries read the small, pre-aggregated target.

### A daily summary

We want daily metrics per country: events, unique users and revenue.
To keep `shop.events` unchanged for later chapters, we will feed a new
empty table with the same columns:

```sql
CREATE TABLE shop.events_live AS shop.events;
```

The **target table** stores partial aggregate *states*:

```sql
CREATE TABLE shop.daily_stats
(
    day     Date,
    country LowCardinality(String),
    events  AggregateFunction(count),
    users   AggregateFunction(uniq, UInt32),
    revenue SimpleAggregateFunction(sum, Decimal(38, 2))
)
ENGINE = AggregatingMergeTree
ORDER BY (day, country);
```

- `AggregateFunction(uniq, UInt32)` stores the internal state of
  `uniq` — a sketch, not a number — so it can be combined later.
- `SimpleAggregateFunction(sum, ...)` is a lighter option for
  functions whose state is just the value: `sum`, `min`, `max`, `any`.

The **materialized view** connects source and target. The `-State`
combinator produces aggregate states instead of final values:

```sql
CREATE MATERIALIZED VIEW shop.daily_stats_mv
TO shop.daily_stats
AS SELECT
    toDate(event_time) AS day,
    country,
    countState() AS events,
    uniqState(user_id) AS users,
    sum(revenue) AS revenue
FROM shop.events_live
GROUP BY day, country;
```

Now insert data into the source, in two batches as an application
would:

```sql
INSERT INTO shop.events_live
SELECT * FROM shop.events WHERE user_id % 2 = 0;

INSERT INTO shop.events_live
SELECT * FROM shop.events WHERE user_id % 2 = 1;
```

Each insert triggered the view, producing a separate set of states.
To read, combine states with the `-Merge` combinator and aggregate
again:

```sql
SELECT
    day,
    countMerge(events) AS events,
    uniqMerge(users) AS users,
    sum(revenue) AS revenue
FROM shop.daily_stats
WHERE country = 'JP'
GROUP BY day
ORDER BY day
LIMIT 3;
```

Compare with the same query on the raw data:

```sql
SELECT
    toDate(event_time) AS day,
    count() AS events,
    uniq(user_id) AS users,
    sum(revenue) AS revenue
FROM shop.events
WHERE country = 'JP'
GROUP BY day
ORDER BY day
LIMIT 3;
```

The answers match, but the view's table is tiny:

```sql
SELECT count() AS summary_rows FROM shop.daily_stats;
```

That is 540 day–country pairs from each of the two inserts. They will
merge into 540 rows eventually, which is why reads must re-aggregate.

Unique counts are the clever part. You cannot add up daily unique
users to get weekly unique users, because the same user is counted
on several days. You *can* merge `uniq` states: `uniqMerge` over seven
daily states gives the correct weekly figure.

### Rules and pitfalls

1. **Views only see new inserts.** Creating a view does not process
   existing data. Backfill with an `INSERT INTO target SELECT ...`
   over the historical data, ideally partition by partition. The
   `POPULATE` keyword exists but loses rows inserted while it runs;
   avoid it.
2. **The view sees only the inserted block**, not the whole table.
   A view that joins against another table only fires on inserts to
   the *left* table. Changes to the right table don't update past
   results.
3. **Always re-aggregate when reading** the target, as with
   `SummingMergeTree`. Rows for the same key from different inserts
   may not be merged yet.
4. **A failing view fails the insert.** Views run synchronously as
   part of the `INSERT`. Keep them simple.
5. **Several views can read one source**, and a view's target can be
   the source of another view, forming a pipeline.

### The Null engine trick

Sometimes you only want the transformed data. Make the source table
use the `Null` engine: it stores nothing, but views on it still see
every insert.

```{.sql .norun}
CREATE TABLE raw_logs (line String) ENGINE = Null;

CREATE MATERIALIZED VIEW parsed_logs_mv TO parsed_logs AS
SELECT
    parseDateTimeBestEffort(splitByChar(' ', line)[1]) AS ts,
    splitByChar(' ', line)[2] AS level,
    line AS message
FROM raw_logs;
```

This is a common pattern for parsing and routing data on ingest.

## Refreshable materialized views

A **refreshable** materialized view is the traditional kind: it re-runs
its whole query on a schedule and replaces the target's contents. Use
it when incremental logic is impossible — complex joins, window
functions, or "top 100 of all time" style results.

```sql
CREATE TABLE shop.top_pages
(
    url       String,
    purchases UInt64
)
ENGINE = MergeTree
ORDER BY url;

CREATE MATERIALIZED VIEW shop.top_pages_mv
REFRESH EVERY 1 HOUR
TO shop.top_pages
AS SELECT url, count() AS purchases
FROM shop.events
WHERE event_type = 'purchase'
GROUP BY url
ORDER BY purchases DESC
LIMIT 5;
```

The first refresh runs immediately. Wait for it, then read:

```sql
SYSTEM WAIT VIEW shop.top_pages_mv;

SELECT * FROM shop.top_pages ORDER BY purchases DESC;
```

`system.view_refreshes` shows each view's status and next refresh.
Options include `REFRESH AFTER 30 MINUTE`, `RANDOMIZE FOR`,
`DEPENDS ON` other views, and `APPEND` to add rows instead of
replacing them.

| | Incremental | Refreshable |
|---|---|---|
| Runs | on every insert | on a schedule |
| Processes | the new block only | the whole query |
| Freshness | real time | up to one interval old |
| Handles joins, windows | with care | yes |

## Projections

A **projection** is a hidden copy of a table's data, stored inside
each part, with a different sort order or pre-aggregated. The query
optimizer uses it automatically when it helps; queries don't change.

Our events table is sorted by `(event_type, event_time)`, so lookups
by `user_id` scan everything. Let's add a projection sorted by user on
a copy of the table:

```sql
CREATE TABLE shop.events_proj AS shop.events;
INSERT INTO shop.events_proj SELECT * FROM shop.events;

ALTER TABLE shop.events_proj
    ADD PROJECTION by_user (SELECT * ORDER BY user_id);

ALTER TABLE shop.events_proj
    MATERIALIZE PROJECTION by_user
SETTINGS mutations_sync = 1;
```

`ADD PROJECTION` affects new inserts; `MATERIALIZE PROJECTION` builds
it for existing parts. Now a lookup by user reads the projection:

```sql
EXPLAIN indexes = 1
SELECT count()
FROM shop.events_proj
WHERE user_id = 42;
```

`ReadFromMergeTree (by_user)` and a handful of granules confirm the
projection was used.

Projections can also pre-aggregate:

```{.sql .norun}
ALTER TABLE shop.events_proj ADD PROJECTION daily
(
    SELECT toDate(event_time), country, count(), sum(revenue)
    GROUP BY toDate(event_time), country
);
```

**Projections versus materialized views:** projections are simpler —
always consistent, no extra tables, picked automatically — but they
cost storage and insert time on every part, and offer less control.
Materialized views can feed different tables, engines and even
clusters.

```sql
DROP VIEW shop.daily_stats_mv;
DROP VIEW shop.top_pages_mv;
DROP TABLE shop.daily_stats;
DROP TABLE shop.top_pages;
DROP TABLE shop.events_live;
DROP TABLE shop.events_proj;
```

## Summary

- Incremental materialized views are insert triggers that aggregate
  each new block into a target table.
- Store `-State` aggregates in `AggregatingMergeTree`; read them
  with `-Merge` and re-aggregate.
- Views don't backfill. Load history with `INSERT ... SELECT`.
- Refreshable views re-run a full query on a schedule.
- Projections store alternative sort orders or aggregates inside a
  table and are used automatically.

## Exercises

1. Create a materialized view that keeps hourly purchase counts and
   revenue per device in a `SummingMergeTree` table.
2. Using `daily_stats`, how would you compute the number of unique
   users per **week**?
3. Why can't you compute weekly unique users by summing daily unique
   user counts?
4. A view joins `events_live` with `users` to add each user's plan.
   A user upgrades from `free` to `pro`. What happens to the rows the
   view already wrote?
