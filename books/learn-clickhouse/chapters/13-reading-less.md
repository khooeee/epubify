# Reading Less

One day a question is slow. It happens to everyone. This chapter is
about what to do next, and nearly all of it comes down to two words:
**read less**.

When people find something slow, they tend to think of bigger
machines. A machine that is twice as big might be twice as quick. A
question that reads a hundredth of the data is a hundred times as
quick, and it's free.

## First, find out

Don't guess. Whenever you ask a question, ClickHouse tells you how
much it read:

```text
5 rows in set. Elapsed: 0.012 sec.
Processed 57.34 thousand rows, 516.06 KB
```

Look at the second line. If it gave you five rows and read fifty
thousand, all is well. If it gave you five rows and read five billion,
you have found your problem.

A server also keeps a diary of every question anyone asks, in a table
called `system.query_log`. It says how long each took and how much it
read. Start there. Often one question, asked by one forgotten chart,
is doing half the work.

Then put `EXPLAIN indexes = 1` in front of it, as in chapter 5, and
see how many granules it reads.

Now you know what's wrong. Here are the remedies, with the strongest
first.

## Sort it properly

Nothing else comes close. If the column you filter by is at the front
of the sorting key, ClickHouse reads a handful of granules. If it
isn't, ClickHouse reads them all.

If two kinds of question need two orders, add a projection. That was
the end of chapter 11.

## Ask for less

`SELECT *` means "every column". In a database that stores columns,
it is the most expensive thing you can say. Name the ones you want.

ClickHouse helps with this. Suppose you ask for long reviews, but
only those from Japan. It reads the country column first, on its own.
It finds the few rows that match, and then reads the reviews for only
those rows. This is called **PREWHERE**, and it happens by itself.

## Leave a note about another column

The sparse index knows about the sorting key. You can add notes about
other columns too. These are called **skip indexes**, because their
only job is to help ClickHouse skip granules.

Let's try to find customer 7 without sorting by customer. For that we
want a **bloom filter**. Picture a bouncer at the door of each granule
with a hazy memory. Ask "is customer 7 in there?" and the bouncer says
either "definitely not" or "maybe". Never "yes". But "definitely not"
is enough to walk on by:

```{.sql .hide}
CREATE TABLE shop.noted AS shop.events;
INSERT INTO shop.noted SELECT * FROM shop.events;
```

```sql
ALTER TABLE shop.noted
    ADD INDEX who user_id TYPE bloom_filter GRANULARITY 1;

ALTER TABLE shop.noted MATERIALIZE INDEX who
    SETTINGS mutations_sync = 1;
```

```sql
SELECT extract(explain, 'Granules.*') AS plan FROM (
    EXPLAIN indexes = 1
    SELECT count() FROM shop.noted WHERE user_id = 7
) WHERE explain LIKE '%Granules: %/%';
```

```{.sql .hide}
DROP TABLE shop.noted;
```

The first line is the sorting key, which couldn't rule anything out.
The second is the bouncer, who ruled out most of it. Customer 7 has
25 rows, so about that many granules is as good as it could be.

There are gentler kinds of note. A `minmax` index writes down the
smallest and largest value in each granule, which is good for prices
and dates. A `set` index writes down all the values, if there are only
a few.

But a note only helps when it lets you skip. Our `device` column says
desktop, mobile or tablet, in no order. Every granule has all three.
Any note about it would say "maybe" every single time. So **check with
`EXPLAIN` before you keep one**.

## Squeeze harder

Data that is smaller on disk is quicker to read. ClickHouse squeezes
everything already, but you can give it hints, called **codecs**.

The best known is `Delta`. Suppose a column holds times: 1000, 1003,
1004, 1009. `Delta` stores the gaps instead: 1000, 3, 1, 5. Small
numbers squeeze better than big ones. After that, `ZSTD` squeezes
whatever is left, harder than usual.

Here is our time column, as it was, and with those two hints:

```{.sql .hide}
CREATE TABLE shop.squeezed (
    event_type LowCardinality(String),
    event_time DateTime('UTC') CODEC(Delta, ZSTD)
) ENGINE = MergeTree ORDER BY (event_type, event_time)
SETTINGS min_bytes_for_wide_part = 0;
INSERT INTO shop.squeezed
SELECT event_type, event_time FROM shop.events;
```

```sql
SELECT table,
    formatReadableSize(data_compressed_bytes) AS on_disk
FROM system.columns
WHERE name = 'event_time' AND table IN ('events', 'squeezed')
ORDER BY table;
```

```{.sql .hide}
DROP TABLE shop.squeezed;
```

It works so well here because the times are sorted, so the gaps are
tiny. Hints only help if they're true. `Delta` on a jumbled column
does nothing much.

## Do the work beforehand

If the same question is asked again and again, answer it once. A
materialized view keeps a running answer, as in chapter 11.

There is a lighter version. Add `SETTINGS use_query_cache = 1` to a
question, and ClickHouse will remember the answer for a minute. If
twenty people open the same chart, only the first has to wait.

## When it runs out of memory

Some questions fail altogether, with the error `MEMORY_LIMIT_EXCEEDED`.
Usually they are making too many piles, or holding too big a table for
a join, or counting exactly what could be counted roughly.

Try these in order. Keep fewer rows. Use `uniq` in place of
`uniqExact`. Put the small table in memory. And if it really must be
that big, ClickHouse can use the disk as extra room. It will be
slower, but it will finish.

## A list for a bad morning

1. Which question is slow? Look in `system.query_log`.
2. How many granules does it read? Use `EXPLAIN indexes = 1`.
3. Can the sorting key help? A projection? A skip index?
4. Is it reading columns it doesn't need?
5. Are the types as small as they could be?
6. Could an answer be about right, or ready beforehand?
7. Only now, think about a bigger machine.

## Summary

- Slow nearly always means reading too much. Measure first.
- The sorting key matters most. Then fewer columns.
- **Skip indexes** rule out granules. They only help if matching rows
  are rare or close together.
- **Codecs** squeeze harder, if the hint suits the data.
- Views and caches save asking twice.

## Exercises

1. A question returns ten rows and reads two billion. Where would you
   look first?
2. Can a bloom filter ever tell you that a customer *is* in a
   granule?
3. Would a skip index on `device` help the shop? Why not?
4. Would `Delta` suit a column of lottery numbers? What about a
   counter that only ever goes up?
