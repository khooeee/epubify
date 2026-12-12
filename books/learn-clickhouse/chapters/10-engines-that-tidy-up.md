# Engines That Tidy Up

Plain MergeTree keeps every row you give it, forever. But merges are a
useful moment. ClickHouse is reading all the rows in a few parts
anyway, and writing them out again in order. While it is there, it
could do a little tidying.

MergeTree has several relatives that do. Each has one extra habit. One
throws away old versions. One adds things up.

## Keep the newest

The shop has a price list, and prices change. Changing a row is hard
in ClickHouse, as we know. But adding one is easy. So we don't change
a price. We write down a new one, with the date:

```{.sql .hide}
CREATE TABLE shop.prices (
    item String, price Decimal(10, 2), since Date
) ENGINE = ReplacingMergeTree(since) ORDER BY item
SETTINGS max_bytes_to_merge_at_max_space_in_pool = 1,
         max_bytes_to_merge_at_min_space_in_pool = 1;
INSERT INTO shop.prices VALUES
    ('lamp', 35, '2026-01-01'), ('pillow', 24, '2026-01-01');
INSERT INTO shop.prices VALUES ('pillow', 26, '2026-03-01');
```

```{.sql .norun}
CREATE TABLE shop.prices (
    item String, price Decimal(10, 2), since Date
) ENGINE = ReplacingMergeTree(since)
ORDER BY item;
```

**ReplacingMergeTree** looks at the sorting key, which here is `item`.
When a merge finds two rows with the same key, it keeps the one with
the latest `since` and drops the other.

Pillows went up in March. Let's look:

```sql
SELECT * FROM shop.prices ORDER BY item, since;
```

Both prices are there! Nothing has been dropped.

That isn't a fault. It's the most important thing to know about every
engine in this chapter: **the tidying happens when parts merge, and
you don't know when that will be**. It might be in ten seconds, or
tonight. Some parts may never meet at all.

So think of these engines as a cleaner who comes when they like. The
house will be tidier on the whole. But you can't promise a guest that
it is tidy now.

## Asking for a tidy answer

There are two ways to get the right answer before the cleaner has
been. The first is to add the word `FINAL`:

```sql
SELECT * FROM shop.prices FINAL ORDER BY item;
```

`FINAL` tidies up as it reads, without changing what is stored. It
used to be slow, and old advice will tell you never to use it. These
days it is usually fine. Try it, and only worry if it's slow.

The second is an old friend from chapter 6. You want the price at the
latest date, and that's what `argMax` is for:

```sql
SELECT item, argMax(price, since) AS price
FROM shop.prices
GROUP BY item
ORDER BY item;
```

```{.sql .hide}
DROP TABLE shop.prices;
```

Both give the right answer whether or not a merge has happened. That
is the test. If your question would give a different answer tomorrow,
with no new data, it isn't finished.

This pattern is how ClickHouse copes with nearly anything that
changes: prices, customers' addresses, the state of an order. Don't
edit. Add the new version, keep the newest, and read with care.

## What about deleting?

The same trick works. To delete something, add a row saying it is
gone. `ReplacingMergeTree` can take a second column, which is 1 for
"deleted" and 0 otherwise. When you read with `FINAL`, anything whose
newest version is marked deleted isn't shown.

## Adding things up

The next relative does sums. Suppose all you want to keep is the
number of visits to each page. Every minute you insert the latest
counts:

```{.sql .hide}
CREATE TABLE shop.tally (page String, visits UInt64)
ENGINE = SummingMergeTree ORDER BY page
SETTINGS max_bytes_to_merge_at_max_space_in_pool = 1,
         max_bytes_to_merge_at_min_space_in_pool = 1;
INSERT INTO shop.tally VALUES ('/lamps', 10), ('/tea', 3);
INSERT INTO shop.tally VALUES ('/lamps', 5), ('/tea', 4);
```

```{.sql .norun}
CREATE TABLE shop.tally (page String, visits UInt64)
ENGINE = SummingMergeTree
ORDER BY page;
```

When **SummingMergeTree** merges two rows with the same key, it adds
them together and keeps one. A million little counts slowly melt into
six rows.

You can guess the catch. At any moment, some haven't melted yet. So
when you read, you must still add up:

```sql
SELECT page, sum(visits) AS visits
FROM shop.tally
GROUP BY page
ORDER BY page;
```

```{.sql .hide}
DROP TABLE shop.tally;
```

If that seems to defeat the purpose, remember what you gained. You're
adding up a few dozen rows, instead of millions.

## The rest of the family

A few more relatives, in case you meet them:

- **AggregatingMergeTree** is like Summing, but for any aggregate: the
  number of different visitors, or the middle order. Chapter 11 needs
  it.
- **CoalescingMergeTree** fills in blanks. If one row has a
  customer's name and another has their address, it merges them into
  one full row.
- **CollapsingMergeTree** cancels a row out when it sees the same row
  marked with a minus one. It's clever and fiddly. Most people use
  Replacing instead.

## Engines that hold nothing

Not every engine stores things. Some are windows onto somewhere else.
A table with the `PostgreSQL` engine looks like a normal table, but
every question is passed along to a PostgreSQL database. There are
engines like this for MySQL, Kafka, Amazon S3 and many more.

And one stores nothing at all. The **`Null`** engine throws away every
row you give it. It sounds like a joke. But hold on to it, because the
[next chapter](#chapter-11) gives it a job.

## Summary

- MergeTree's relatives tidy rows while merging.
- **ReplacingMergeTree** keeps the newest row for each key.
  **SummingMergeTree** adds rows together.
- You never know when a merge will happen, so never rely on it. Read
  with `FINAL`, `argMax`, or a fresh `sum`.
- To change something, add a new version. To delete it, add a row
  saying it's gone.
- Some engines store nothing, and pass questions somewhere else.

## Exercises

1. Why can a `ReplacingMergeTree` table still show two prices for the
   same pillow?
2. A friend checks the table, sees only one price, and removes the
   word `FINAL` from their program. What would you tell them?
3. Why must you still use `sum` when reading a `SummingMergeTree`
   table?
4. How would you use these ideas to keep each customer's current
   address?
