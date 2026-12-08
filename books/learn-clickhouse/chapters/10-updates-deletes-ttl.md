# Changing Data: Updates, Deletes and TTL

ClickHouse is built for data that is written once and read many times.
Parts are immutable, so changing a row means rewriting or patching
the part that holds it. Still, real systems need to fix mistakes,
honour deletion requests, and expire old data. ClickHouse offers
several tools, from heavy to light.

We'll work on a copy so `shop.events` stays unchanged. The two
settings at the end enable lightweight updates, covered below:

```sql
CREATE TABLE shop.events_edit AS shop.events
ENGINE = MergeTree
ORDER BY (event_type, event_time)
SETTINGS enable_block_number_column = 1,
         enable_block_offset_column = 1;

INSERT INTO shop.events_edit SELECT * FROM shop.events;
```

## Mutations: ALTER TABLE UPDATE and DELETE

The oldest tool is a **mutation**:

```sql
ALTER TABLE shop.events_edit
    UPDATE url = '/home' WHERE url = '/page/0'
SETTINGS mutations_sync = 1;
```

A mutation rewrites every part that contains matching rows — or, for
`UPDATE`, the affected columns in those parts. It runs in the
background; `mutations_sync = 1` makes the statement wait. Progress
is visible in `system.mutations`:

```sql
SELECT command, is_done
FROM system.mutations
WHERE table = 'events_edit';
```

Mutations are heavy: changing one row in a 100 GB part rewrites that
part. They are fine for occasional bulk corrections or schema
changes, but not for routine row-by-row updates. They are also not
atomic across parts: a query running during a mutation may see some
parts changed and others not.

`ALTER TABLE ... DELETE WHERE ...` works the same way.

## Lightweight deletes

The standard `DELETE` statement is much cheaper:

```sql
DELETE FROM shop.events_edit WHERE user_id = 42;

SELECT count() AS rows_for_42
FROM shop.events_edit
WHERE user_id = 42;
```

Instead of rewriting data, a lightweight delete writes a hidden
`_row_exists` mask marking the deleted rows. Queries skip them
immediately; the rows are physically removed by later merges. Use it
for GDPR-style deletions and occasional clean-ups.

Two cautions: deleted rows still occupy disk until merges run, and
deleting a large fraction of a table is better done by dropping
partitions or creating a new table.

## Lightweight updates

Recent versions add a standard `UPDATE` statement. Instead of
rewriting parts, it writes small **patch parts** containing only the
changed values, which are applied when reading and folded in during
merges. The table must track each row's origin, which is what the two
settings on our copy enabled.

```sql
UPDATE shop.events_edit
SET revenue = revenue * 2
WHERE event_type = 'purchase' AND country = 'BR';

SELECT sum(revenue) AS br_revenue
FROM shop.events_edit
WHERE country = 'BR';
```

The patch shows up as its own part:

```sql
SELECT name, rows
FROM system.parts
WHERE table = 'events_edit' AND active;
```

Lightweight updates are far cheaper than mutations, but every query
pays a little to apply pending patches. They suit frequent small
corrections. For high-volume changes, the patterns below still win.

## Designing for change instead

Often the best "update" is an insert:

- **Versioned rows.** Insert the new version of a row into a
  `ReplacingMergeTree` and let merges discard the old one (chapter 7).
  This is how CDC pipelines handle updates.
- **Delete markers.** Insert a row with `is_deleted = 1` into a
  `ReplacingMergeTree` with the `is_deleted` parameter.
- **Append-only facts.** Many "updates" are really new events. An
  order that ships is a new `shipped` event, not a changed row.

| Need | Best tool |
|---|---|
| Entity changes often (profiles, orders) | `ReplacingMergeTree` |
| Remove some users' data | `DELETE FROM` |
| Fix a few values | `UPDATE` |
| Bulk rewrite or backfill a column | `ALTER TABLE ... UPDATE` |
| Remove a month of data | `DROP PARTITION` |
| Expire data by age | TTL |

## Partition operations

Partitions (chapter 4) can be manipulated as units, which is
instantaneous and cheap:

```{.sql .norun}
-- Remove a whole month
ALTER TABLE events DROP PARTITION 202601;

-- Swap in a corrected month built in a staging table
ALTER TABLE events REPLACE PARTITION 202601 FROM events_staging;

-- Copy a partition between tables with the same structure
ALTER TABLE events_archive ATTACH PARTITION 202601 FROM events;
```

A powerful pattern for corrections is to rebuild a partition in a
staging table with `INSERT ... SELECT`, check it, then `REPLACE
PARTITION`. Readers never see a half-fixed state.

## TTL: expiring data automatically

**TTL** (time to live) rules let ClickHouse remove or move data as it
ages. They are applied during merges.

### Row TTL

Delete rows once they are old. Here we keep page views for 30 days
but keep other events forever:

```sql
CREATE TABLE shop.events_ttl AS shop.events
ENGINE = MergeTree
ORDER BY (event_type, event_time)
TTL event_time + INTERVAL 30 DAY
    DELETE WHERE event_type = 'view';

INSERT INTO shop.events_ttl SELECT * FROM shop.events;
```

All our data is from early 2026, well over 30 days ago. TTL is
applied during merges, so force one to see the result:

```sql
OPTIMIZE TABLE shop.events_ttl FINAL;

SELECT event_type, count() AS events
FROM shop.events_ttl
GROUP BY event_type
ORDER BY events DESC;
```

The views are gone. In production, merges apply TTL on their own;
`merge_with_ttl_timeout` controls how often parts are re-checked.
Combined with monthly partitions and `ttl_only_drop_parts = 1`,
ClickHouse drops whole expired parts instead of rewriting them.

### Column TTL

A column can expire on its own, resetting to its default value. This
is useful for dropping detailed data, such as full URLs or IP
addresses, after a while:

```sql
CREATE TABLE shop.visits
(
    event_time DateTime('UTC'),
    user_id    UInt32,
    ip         String TTL event_time + INTERVAL 30 DAY
)
ENGINE = MergeTree
ORDER BY event_time;

INSERT INTO shop.visits VALUES
    ('2026-01-05 10:00:00', 1, '203.0.113.7'),
    ('2026-01-05 11:00:00', 2, '198.51.100.4');

OPTIMIZE TABLE shop.visits FINAL;

SELECT * FROM shop.visits;
```

### Moving and rolling up

TTL can do more than delete:

```{.sql .norun}
-- Move old data to cheaper storage
TTL event_time + INTERVAL 30 DAY TO VOLUME 'cold',
    event_time + INTERVAL 1 YEAR DELETE

-- Replace old detail with an hourly rollup
TTL event_time + INTERVAL 90 DAY
    GROUP BY event_type, toStartOfHour(event_time)
    SET duration_ms = avg(duration_ms)
```

Tiered storage needs a storage policy with several disks or volumes,
such as local SSD and S3, defined in the server configuration.

```sql
DROP TABLE shop.events_edit;
DROP TABLE shop.events_ttl;
DROP TABLE shop.visits;
```

## Schema changes

Most schema changes are cheap because columns are stored separately:

- `ADD COLUMN` and `DROP COLUMN` are metadata changes or simple file
  removals.
- `MODIFY COLUMN` to a new type rewrites that column as a mutation.
- `RENAME COLUMN` is a metadata change.
- Changing `ORDER BY` beyond appending a new column is impossible;
  create a new table and copy the data.

## Summary

- Parts are immutable; changing data means rewriting or patching.
- `ALTER TABLE ... UPDATE/DELETE` mutations are heavy; use them
  rarely.
- `DELETE FROM` and `UPDATE` are lightweight and suit routine
  corrections.
- Prefer designs that insert instead of update, such as
  `ReplacingMergeTree`.
- Partition operations and TTL manage data lifecycle cheaply.

## Exercises

1. Delete all events from user 99 in `events_edit`. How would you
   confirm the deletion?
2. Write a TTL clause that moves data to a `cold` volume after 7 days
   and deletes it after 90 days.
3. A table holds 3 years of logs partitioned by month. You must
   delete everything older than one year. What is the cheapest way?
4. Why is changing `ORDER BY` impossible in place?
