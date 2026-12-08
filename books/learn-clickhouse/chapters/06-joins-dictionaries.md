# Joins and Dictionaries

ClickHouse supports the full range of SQL joins. It also has a
reputation for being "bad at joins", which was fair years ago and is
much less true now. Still, joins are where most performance surprises
come from, so it pays to know how they work and what the alternatives
are.

## Join basics

Revenue by subscription plan needs both tables:

```sql
SELECT
    u.plan,
    count() AS purchases,
    sum(e.revenue) AS revenue
FROM shop.events AS e
INNER JOIN shop.users AS u ON e.user_id = u.user_id
WHERE e.event_type = 'purchase'
GROUP BY u.plan
ORDER BY revenue DESC;
```

All the standard types are supported: `INNER`, `LEFT`, `RIGHT`,
`FULL` and `CROSS`. ClickHouse adds a few of its own:

- **`SEMI` and `ANTI` joins** return rows that do or don't have a
  match, without duplicating rows.
- **`ANY` joins** take at most one matching row from the other side.
- **`ASOF` joins** match the closest row in time (see below).

Users who never made a purchase:

```sql
SELECT count() AS never_purchased
FROM shop.users AS u
LEFT ANTI JOIN
(
    SELECT user_id FROM shop.events
    WHERE event_type = 'purchase'
) AS p ON u.user_id = p.user_id;
```

The same with `NOT IN`, which is often just as fast:

```sql
SELECT count() AS never_purchased
FROM shop.users
WHERE user_id NOT IN
(
    SELECT user_id FROM shop.events
    WHERE event_type = 'purchase'
);
```

### Missing values in outer joins

In an outer join, ClickHouse fills unmatched columns with the type's
default (0 or empty string), not `NULL`. Set `join_use_nulls = 1` for
standard SQL behaviour.

## How a hash join works

The default join algorithm is a **hash join**:

1. ClickHouse reads one side — the *build* side — and puts it into an
   in-memory hash table.
2. It streams the other side — the *probe* side — and looks up each
   row in the hash table.

The build side must fit in memory. Historically, the build side was
always the **right** table, so the rule was "put the smaller table on
the right". Recent versions estimate sizes and swap sides when that is
cheaper (the `query_plan_join_swap_table` setting). Putting the small
table on the right is still a good habit.

### Join algorithms

The `join_algorithm` setting chooses the strategy. The default tries a
*direct* lookup (for dictionaries and key–value tables), then a hash
join. Others are useful for big joins:

| Algorithm | Use when |
|---|---|
| `hash` | the build side fits in memory (default) |
| `grace_hash` | the build side is too big; spills to disk |
| `full_sorting_merge` | both sides are large; sorts and merges |
| `partial_merge` | memory is very tight; slowest |
| `direct` | the right side is a dictionary or key–value table |

You can list several, in order of preference:

```{.sql .norun}
SET join_algorithm = 'parallel_hash,grace_hash';
```

## Making joins fast

1. **Filter before joining.** Push filters into subqueries so less
   data reaches the join. The optimizer does this for simple cases,
   but explicit is safer.
2. **Select only the columns you need** from each side.
3. **Join on the sorting key** when both tables are sorted by it; the
   `full_sorting_merge` algorithm can then skip the sort.
4. **Use `IN` instead of a join** when you only need to filter.
5. **Denormalise at insert time** when the same join runs on every
   query. Storing `plan` in the events table removes the join
   entirely.
6. **Use a dictionary** for lookups against a small table.

## ASOF joins: matching in time

An `ASOF` join matches each row with the *closest* row on the other
side, according to an inequality. It is perfect for "what was the
value at that moment?" questions: exchange rates, prices, or a user's
plan at the time of an event.

Suppose user 7 changed plans over time:

```sql
CREATE TABLE shop.plan_changes
(
    user_id    UInt32,
    changed_at DateTime('UTC'),
    plan       LowCardinality(String)
)
ENGINE = MergeTree
ORDER BY (user_id, changed_at);

INSERT INTO shop.plan_changes VALUES
    (7, '2025-06-01 00:00:00', 'free'),
    (7, '2026-02-01 00:00:00', 'pro'),
    (7, '2026-03-15 00:00:00', 'team');
```

Which plan was user 7 on for each purchase or signup?

```sql
SELECT e.event_time, e.event_type, p.plan
FROM shop.events AS e
ASOF JOIN shop.plan_changes AS p
    ON e.user_id = p.user_id
   AND e.event_time >= p.changed_at
WHERE e.user_id = 7
  AND e.event_type IN ('signup', 'purchase')
ORDER BY e.event_time;
```

The `ON` clause needs at least one equality plus exactly one
inequality. For each event, ClickHouse picks the latest plan change at
or before the event time.

```sql
DROP TABLE shop.plan_changes;
```

## Dictionaries

A **dictionary** is an in-memory key–value store that ClickHouse keeps
loaded from a source: a ClickHouse table, a file, PostgreSQL, MySQL,
an HTTP endpoint, and more. Lookups with `dictGet` are very fast, and
the dictionary refreshes itself on a schedule.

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
```

- `SOURCE` says where the data comes from.
- `LAYOUT` says how it is stored in memory. `FLAT` is an array indexed
  by key, ideal for dense integer keys. `HASHED` suits sparse keys,
  `COMPLEX_KEY_HASHED` suits string or composite keys, and
  `RANGE_HASHED` handles values valid over date ranges.
- `LIFETIME` reloads the data every 300–600 seconds; the random
  spread stops many servers from reloading at once.

Look up one value:

```sql
SELECT dictGet('shop.users_dict', 'plan', 7) AS plan;
```

Or use it in place of a join:

```sql
SELECT
    dictGet('shop.users_dict', 'plan', user_id) AS plan,
    sum(revenue) AS revenue
FROM shop.events
GROUP BY plan
ORDER BY revenue DESC;
```

This gives the same result as the join earlier, but there is no hash
table to build per query: the dictionary is already in memory.

Related functions: `dictGetOrDefault`, `dictHas`, and
`dictGetHierarchy` for tree-shaped data. You can also query a
dictionary like a table: `SELECT * FROM shop.users_dict`.

### When to use which

| Situation | Choose |
|---|---|
| Small, slowly changing lookup table | dictionary |
| Large table, ad-hoc analysis | join |
| Same join on every query | denormalise at insert |
| Value at a point in time | `ASOF` join |
| Only filtering by another table | `IN` subquery |

```sql
DROP DICTIONARY shop.users_dict;
```

## Summary

- ClickHouse supports all standard joins plus `SEMI`, `ANTI`, `ANY`
  and `ASOF`.
- Hash joins hold one side in memory. Keep it small, and choose
  `grace_hash` or `full_sorting_merge` for big joins.
- Outer joins fill missing values with defaults unless
  `join_use_nulls = 1`.
- Dictionaries give fast in-memory lookups that replace many joins.
- Denormalising is often the fastest join of all.

## Exercises

1. Compute average purchase revenue by user age band (18–29, 30–44,
   45+) using a join.
2. Rewrite the same query with `dictGet`.
3. How many users signed up (in `shop.users`) in 2025 but have no
   `signup` event in `shop.events`?
4. Why might a `LEFT JOIN` return `0` for a user's age instead of
   `NULL`, and how do you change that?
