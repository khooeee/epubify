# ClickHouse SQL

ClickHouse SQL looks like the SQL you know, with extensions that make
analytical queries shorter and faster. This chapter covers the parts
you will use every day: aggregate functions and their combinators,
arrays, funnels, `LIMIT BY`, `WITH FILL` and window functions.

## Small conveniences

A few things work differently from most databases, in a good way:

- **Aliases can be used anywhere** in the query, including in
  `WHERE`, `GROUP BY` and other expressions in the `SELECT`.
- **`GROUP BY ALL`** groups by every non-aggregated column.
- **`WITH expr AS name`** defines a constant you can reuse.

```sql
WITH 0.2 AS tax
SELECT
    country,
    sum(revenue) AS gross,
    round(gross * (1 - tax), 2) AS net
FROM shop.events
WHERE event_type = 'purchase'
GROUP BY ALL
ORDER BY gross DESC
LIMIT 3;
```

`WITH name AS (subquery)` works too, as a common table expression.

## Aggregate functions

Beyond `count`, `sum`, `avg`, `min` and `max`, ClickHouse ships
hundreds of aggregate functions. The essentials:

| Function | Returns |
|---|---|
| `uniq(x)` | approximate distinct count (fast) |
| `uniqExact(x)` | exact distinct count (memory-hungry) |
| `quantile(0.95)(x)` | approximate 95th percentile |
| `median(x)` | approximate median |
| `topK(n)(x)` | approximate most frequent values |
| `argMax(a, b)` | the value of `a` where `b` is largest |
| `any(x)` | any value from the group |
| `groupArray(x)` | all values as an array |

Some functions take *parameters* in a first set of parentheses and
arguments in a second, as in `quantile(0.95)(duration_ms)`.

### Approximate versus exact

`uniq` keeps a small fixed-size sketch instead of a set of every
value, so it is fast and uses little memory. On large data the error
is typically well under 2%:

```sql
SELECT
    uniq(user_id, url) AS approx,
    uniqExact(user_id, url) AS exact,
    round(100 * (approx - exact) / exact, 3) AS error_pct
FROM shop.events;
```

On billions of rows `uniqExact` may run out of memory where `uniq`
finishes in seconds. Use exact functions only when you need them.

### argMax: the latest value per key

"What was each user's most recent event?" is awkward in standard SQL.
`argMax` makes it one line:

```sql
SELECT
    user_id,
    argMax(event_type, event_time) AS last_event,
    max(event_time) AS last_seen
FROM shop.events
WHERE user_id IN (1, 2, 3)
GROUP BY user_id
ORDER BY user_id;
```

## Combinators

A *combinator* is a suffix that changes how an aggregate function
works. The most useful is `-If`, which aggregates only rows matching a
condition. It lets you compute many filtered metrics in one pass:

```sql
SELECT
    countIf(event_type = 'purchase') AS purchases,
    sumIf(revenue, device = 'mobile') AS mobile_revenue,
    round(avgIf(duration_ms, event_type = 'view'))
        AS avg_view_ms
FROM shop.events;
```

Others:

- `-Distinct`: `sumDistinct(x)` sums distinct values.
- `-Array`: `sumArray(arr)` aggregates the elements of arrays.
- `-OrDefault` / `-OrNull`: what to return for an empty group.
- `-State` and `-Merge`: store and combine partial aggregates. These
  power materialized views (chapter 8).

Combinators stack: `uniqArrayIf(tags, active)`.

## Conditional expressions

`if(cond, a, b)`, `multiIf(c1, a, c2, b, ..., else)` and standard
`CASE WHEN` all work. `multiIf` is the compact choice:

```sql
SELECT
    multiIf(duration_ms < 5000, 'bounce',
            duration_ms < 30000, 'normal',
            'engaged') AS bucket,
    count() AS views
FROM shop.events
WHERE event_type = 'view'
GROUP BY bucket
ORDER BY views DESC;
```

## Arrays

Arrays are first-class in ClickHouse and unlock elegant solutions.
`groupArray` collects values into an array per group:

```sql
SELECT user_id, groupArray(event_type) AS journey
FROM
(
    SELECT user_id, event_type
    FROM shop.events
    WHERE user_id = 7
    ORDER BY event_time
    LIMIT 6
)
GROUP BY user_id;
```

Higher-order functions take a lambda, written `x -> expr`:

```sql
WITH [3, 1, 4, 1, 5, 9, 2, 6] AS a
SELECT
    arrayFilter(x -> x > 3, a) AS big,
    arrayMap(x -> x * x, a) AS squares,
    arraySort(a) AS sorted,
    arrayCumSum(a) AS running,
    arrayReduce('max', a) AS biggest
FORMAT Vertical;
```

`arrayJoin` does the opposite of `groupArray`: it turns each element
into its own row.

```sql
SELECT arrayJoin(['a', 'b', 'c']) AS letter, 1 AS one;
```

The `ARRAY JOIN` clause does the same for array columns of a table,
keeping the other columns.

## Funnels and retention

Product analytics is ClickHouse's home turf, and it has functions for
the classic questions. `windowFunnel(window)(time, cond1, cond2, ...)`
returns how far along a sequence of steps each user got within the
window (in seconds):

```sql
SELECT level, count() AS users
FROM
(
    SELECT
        user_id,
        windowFunnel(7 * 86400)(
            event_time,
            event_type = 'view',
            event_type = 'click',
            event_type = 'purchase'
        ) AS level
    FROM shop.events
    GROUP BY user_id
)
GROUP BY level
ORDER BY level;
```

Read it as: 5,202 users viewed, then clicked, then purchased within
one week. Related functions include `retention`, `sequenceMatch` and
`sequenceCount`.

## LIMIT BY: top N per group

`LIMIT n BY expr` keeps the first `n` rows for each value of `expr`.
Top two purchased pages per country:

```sql
SELECT country, url, count() AS purchases
FROM shop.events
WHERE event_type = 'purchase'
GROUP BY ALL
ORDER BY country, purchases DESC
LIMIT 2 BY country
LIMIT 6;
```

In other databases this needs a window function and a subquery.

## WITH FILL: filling gaps

Time series often have gaps. `ORDER BY ... WITH FILL` inserts the
missing rows:

```sql
SELECT toDate(event_time) AS day, count() AS events
FROM shop.events
WHERE user_id = 7
GROUP BY day
ORDER BY day WITH FILL
LIMIT 5;
```

Add `FROM`, `TO` and `STEP` to control the range:
`ORDER BY hour WITH FILL STEP INTERVAL 1 HOUR`.

## Window functions

Standard window functions work as you would expect. A running total
and a seven-day moving average of daily revenue:

```sql
SELECT
    day,
    revenue,
    sum(revenue) OVER (ORDER BY day) AS running,
    round(avg(revenue) OVER (
        ORDER BY day
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS avg_7d
FROM
(
    SELECT toDate(event_time) AS day, sum(revenue) AS revenue
    FROM shop.events
    GROUP BY day
)
ORDER BY day
LIMIT 5;
```

Ranking functions such as `rank()`, `row_number()` and `lag`-style
`lagInFrame()` are available too.

## Query parameters

Never paste user input into SQL strings. Use typed parameters
instead. In the client you set them with `--param_name=value`; inside
a session you can use `SET`:

```sql
SET param_country = 'JP';

SELECT count() AS events
FROM shop.events
WHERE country = {country:String};
```

HTTP clients pass them as `param_country=JP` in the URL.

## Settings per query

Most behaviour is controlled by settings, which you can set for a
session with `SET` or for a single query with a `SETTINGS` clause:

```sql
SELECT count() AS events
FROM shop.events
SETTINGS max_threads = 2;
```

`system.settings` lists them all with descriptions.

## Summary

- Aliases work anywhere, and `GROUP BY ALL` saves typing.
- Use approximate functions (`uniq`, `quantile`, `topK`) unless you
  need exact answers.
- `-If` combinators compute many filtered metrics in one scan.
- Arrays and higher-order functions, `windowFunnel`, `LIMIT BY` and
  `WITH FILL` make analytical queries short.
- Use typed query parameters for user input.

## Exercises

1. For each device, compute the number of purchases and the purchase
   rate (purchases ÷ views) in a single query using `-If`
   combinators.
2. Find the three users with the highest total revenue, and the
   country of their most recent event.
3. Using `LIMIT BY`, list the most viewed page for each device.
4. Compute the median and 99th percentile of `duration_ms` per
   `event_type` in one query using `quantiles`.
