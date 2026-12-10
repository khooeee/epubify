# The Sparse Index

If you remember one chapter of this book tomorrow morning, make it
this one. It explains why some questions read eight thousand rows and
others read a million, and how to make sure yours are the first kind.

## The words at the top of the page

Open a paper dictionary to find the word *pillow*. You don't read
every page. You look at the words printed at the top of each one,
flick to the page that starts just before *pillow*, and read down.

Those top words don't tell you where *pillow* is. They tell you which
page it must be on, if it's there at all. That is enough, because
reading a single page is quick.

ClickHouse does the same. It divides a sorted table into pages of
8,192 rows. It calls each page a **granule**. For each granule it
writes down one thing: the sorting key of the first row. Those notes
are the **primary index**.

Because it has one note for every 8,192 rows, it is called a
**sparse** index. Most databases keep a note for every row, and for a
billion rows that is a book of its own. ClickHouse's notes for a
billion rows come to about 122,000 lines. They fit easily in memory.

## Seeing it work

Our million rows make 123 granules. Recall how the table is sorted:

```{.sql .norun}
ORDER BY (event_type, event_time)
```

All the baskets come first, then the purchases, then the searches,
then the views. Within each, rows run from January to March.

The word `EXPLAIN` in front of a question asks ClickHouse for its
plan. How much must it read to find all the purchases?

```sql
SELECT extract(explain, 'Granules.*') AS plan FROM (
    EXPLAIN indexes = 1
    SELECT count() FROM shop.events
    WHERE event_type = 'purchase'
) WHERE explain LIKE '%Granules: %/%';
```

Seven granules out of 123. ClickHouse looked at its notes, saw where
the purchases begin and end, and ignored everything else.

Now ask for everyone in Japan instead:

```sql
SELECT extract(explain, 'Granules.*') AS plan FROM (
    EXPLAIN indexes = 1
    SELECT count() FROM shop.events
    WHERE country = 'JP'
) WHERE explain LIKE '%Granules: %/%';
```

All of them. The table isn't sorted by country, so visits from Japan
could be on any page. The notes are no help, and ClickHouse reads the
lot. Same table, same number of rows, nearly eighteen times the work.

## First one column, then the next

A dictionary is sorted by the first letter of each word, and then by
the second. Our table works that way too, with whole columns instead
of letters. So we can be more exact. Searches, on the first of March:

```sql
SELECT extract(explain, 'Granules.*') AS plan FROM (
    EXPLAIN indexes = 1
    SELECT count() FROM shop.events
    WHERE event_type = 'search'
      AND toDate(event_time) = '2026-03-01'
) WHERE explain LIKE '%Granules: %/%';
```

One page. It found the searches, and then, because those are sorted
by time, went right to the day.

What if you know the second letter but not the first? Finding every
word with *i* as its second letter means looking in every section of
the dictionary. Let's ask for a day, and leave out the event type:

```sql
SELECT extract(explain, 'Granules.*') AS plan FROM (
    EXPLAIN indexes = 1
    SELECT count() FROM shop.events
    WHERE toDate(event_time) = '2026-03-01'
) WHERE explain LIKE '%Granules: %/%';
```

Still very few. There are only four event types, so there are only
four sections to look in, and each is sorted by time. ClickHouse hops
between them.

That worked because the first column has few different values. If we
had sorted by customer first, there would be fifty thousand little
sections, and the day would be no help at all.

## Choosing what to sort by

The sorting key is the most important choice you make about a table.
Here is how to make it:

1. **Start with your questions.** Which columns appear after `WHERE`
   again and again? Those belong in the key.
2. **Put columns with few different values first.** Event type before
   customer. This keeps the sections long.
3. **Put time near the end.** Nearly every question has a range of
   dates in it, and it works well as the final step.
4. **Stop at three or four columns.** Each one helps less than the one
   before.

Choose carefully, because you can't easily change your mind. The rows
are stored in that order. A new order means writing the whole table
again.

## Sorting also squeezes

There is a bonus. Remember that neighbours that look alike compress
well. Sorting puts look-alikes together.

Our event type column is the first column of the key. Its million
values are just four words, each repeated for hundreds of thousands
of rows in an unbroken run. Compare it with `country`, which isn't
sorted:

```sql
SELECT
    name,
    formatReadableSize(data_compressed_bytes) AS on_disk
FROM system.columns
WHERE table = 'events' AND name IN ('event_type', 'country');
```

Two columns of short words, a million of each. One is more than a
hundred times smaller than the other. All we did was sort it.

## When one order isn't enough

Sometimes two kinds of question both matter. The shop asks about
event types all day. But the help desk asks about single customers,
and customers aren't in the key.

You can't sort one table two ways, any more than you can sort a
bookshelf by author and by colour at the same time. But there are
ways around it: keep a second copy in a different order, or add extra
notes about another column. Chapters 11 and 13 come back to this.

## Summary

- ClickHouse divides sorted rows into **granules** of 8,192.
- The **sparse index** notes the first key of each granule, like the
  words at the top of a dictionary page.
- A question about the key's first column reads very little. A
  question about a column outside the key reads everything.
- Build the key from the columns you filter by most. Put the ones with
  few different values first, and time near the end.
- Sorted columns also compress far better.

## Exercises

1. How can ClickHouse's index for a billion rows fit in memory, when
   other databases' indexes can't?
2. A table of weather readings is sorted by `(city, time)`. Which is
   cheaper: one city for all time, or one hour in all cities?
3. A company stores log messages from 40 programs. People nearly
   always ask about one program over a few hours. What should the
   sorting key be?
4. Why put a column with few different values first?
