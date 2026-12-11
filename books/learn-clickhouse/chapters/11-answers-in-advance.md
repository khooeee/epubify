# Answers in Advance

The quickest question to answer is one you've answered already.

Every morning, the shop's owner wakes up, opens a screen and asks the
same thing: how many visits, and how much money, on each day so far?
Every morning, ClickHouse reads the whole table to find out. But
yesterday's total isn't going to change. Why count it again?

## The clerk at the door

A **materialized view** is a way of keeping a running answer. The name
is a mouthful. Think of a clerk who sits at the door of a table.

Each time a batch of rows arrives, the clerk looks through it on the
way in. They work out a small answer about *that batch*, and jot it
down in a notebook of their own. They never go inside to look at the
old rows. They don't need to. They saw them when they came in.

So there are three things: the big table, the clerk, and the clerk's
notebook. Here is the notebook. It is a `SummingMergeTree`, from the
[last chapter](#chapter-10), so its lines add themselves up:

```{.sql .hide}
CREATE TABLE shop.live AS shop.events;
```

```sql
CREATE TABLE shop.daily (
    day Date, visits UInt64, earned Decimal(38, 2)
) ENGINE = SummingMergeTree
ORDER BY day;
```

And here is the clerk, sitting at the door of a table called
`shop.live`:

```sql
CREATE MATERIALIZED VIEW shop.clerk TO shop.daily AS
SELECT
    toDate(event_time) AS day,
    count() AS visits,
    sum(revenue) AS earned
FROM shop.live
GROUP BY day;
```

Now a million rows walk through the door:

```sql
INSERT INTO shop.live SELECT * FROM shop.events;

SELECT day, sum(visits) AS visits, sum(earned) AS earned
FROM shop.daily
GROUP BY day
ORDER BY day LIMIT 3;
```

That last question didn't touch the million rows. It read the clerk's
notebook, which has one line for each of ninety days:

```sql
SELECT count() AS lines FROM shop.daily FINAL;
```

From a million rows to ninety. That is the whole idea. The work was
done once, as the rows arrived, and spread out so thinly that nobody
noticed.

## What the clerk doesn't see

The clerk is simple-minded, and it helps to know how:

- **They only see new rows.** Anything that was in the table before
  they sat down is missing from the notebook. You have to add those
  yourself, once, with an ordinary insert.
- **They see one batch at a time.** They can't know what else is in
  the table. That is why the notebook needs adding up when you read
  it.
- **They don't see changes.** Delete a row from the big table, and
  the notebook still counts it.
- **They can block the door.** If the clerk's work fails, the whole
  insert fails. Give them easy jobs.

## Counting people twice

There's a trap here, and almost everyone falls in. Let's say the clerk
notes the number of different visitors each day. Monday had 100, and
Tuesday had 100. How many over both days?

Not 200. Customer 7 might have come on both. If nobody new came on
Tuesday, the answer is 100. From the two numbers alone, *there is no
way to tell*. The information is gone.

Remember the ticket trick from chapter 6. To count different people,
`uniq` gives out numbered tickets, and holds on to a few. The number
it tells you is worked out from the handful. So the answer is simple:
don't write down the number. **Write down the handful of tickets.** Two
handfuls can be put together, and any ticket that's in both counts
once.

ClickHouse calls that handful a **state**. Add `State` to the name of
an aggregate function and it gives you the handful. Add `Merge`, and
it combines several and gives you the number:

```sql
SELECT sum(visitors) AS added_up,
    uniqMerge(handful) AS combined
FROM (
    SELECT uniq(user_id) AS visitors,
        uniqState(user_id) AS handful
    FROM shop.events GROUP BY toDate(event_time)
);
```

Adding up the days gives a huge number, because the same people keep
coming back. Combining the handfuls gives the truth: fifty thousand.

Nearly any aggregate can be stored this way. The engine that keeps
handfuls in a table, and combines them during merges, is the
`AggregatingMergeTree` from the [last chapter](#chapter-10).

## A clerk with no room behind them

Now the `Null` engine makes sense. Suppose you never need the raw
rows, only the clerk's notes. Make the big table a `Null` table. Rows
arrive, the clerk jots down what matters, and the rows vanish. It is a
door with a clerk and no room behind it.

People use this to clean up messy data on its way in. The clerk reads
each untidy line, and writes a neat one somewhere else.

## A clerk with an alarm clock

Some answers can't be built up from batches. "The ten best customers
of all time" needs to see everything at once.

For those there is a second kind, the **refreshable** materialized
view. It doesn't sit at the door. It sleeps, and an alarm wakes it
every so often. Then it asks its whole question from the start, and
replaces the old answer:

```{.sql .norun}
CREATE MATERIALIZED VIEW shop.best REFRESH EVERY 1 HOUR
TO shop.best_customers AS
SELECT user_id, sum(revenue) AS spent
FROM shop.events
GROUP BY user_id
ORDER BY spent DESC LIMIT 10;
```

The first kind is always up to date, but can only do sums that build
up. This kind can do anything, but may be an hour behind.

## A second order

Chapter 5 left us with a problem. The events are sorted by type, and
the help desk wants them by customer.

A **projection** is a second copy of a table, in another order, kept
inside the same table. You never ask for it by name. ClickHouse picks
whichever copy suits your question:

```sql
ALTER TABLE shop.live
    ADD PROJECTION by_customer (SELECT * ORDER BY user_id);

ALTER TABLE shop.live
    MATERIALIZE PROJECTION by_customer
    SETTINGS mutations_sync = 1;
```

Now look for customer 7:

```sql
SELECT extract(explain, 'Granules.*') AS plan FROM (
    EXPLAIN indexes = 1
    SELECT count() FROM shop.live WHERE user_id = 7
) WHERE explain LIKE '%Granules: %/%';
```

```{.sql .hide}
DROP VIEW shop.clerk;
DROP TABLE shop.daily;
DROP TABLE shop.live;
```

One granule, where there used to be 123. The price is a second copy on
disk, and a little more work for each insert.

## Summary

- A **materialized view** works out a small answer from each batch as
  it arrives, and saves it in another table.
- It sees only new rows, one batch at a time.
- Counts of different people can't be added up. Store a **state** with
  `uniqState`, and combine states with `uniqMerge`.
- A **refreshable** view asks its whole question again on a timer.
- A **projection** keeps a second copy of a table in another order.

## Exercises

1. You add a clerk to a table that already holds a year of rows. What
   does their notebook say about last year?
2. On Saturday a shop had 300 different visitors, and on Sunday 200.
   What is the smallest number it could have had over the weekend?
   The largest?
3. The owner wants "our ten best customers ever". Which kind of view
   should they use, and why?
4. Why not give every table five projections, just in case?
