# Changing Your Mind

Parts never change. It's what makes ClickHouse quick, and we have
leaned on it for eight chapters. But life is messy. A customer asks
you to forget them. Somebody loads the same file twice. The price of a
blanket was wrong for a week.

You can change data in ClickHouse. There are several ways, from a
pencil to a furnace. The skill is in picking the lightest one that
does the job.

## Recopying the page

Imagine a book written in ink. To change one word, you could copy out
the whole page with the new word in it, and throw the old page away.

That is the oldest way ClickHouse has, called a **mutation**:

```{.sql .norun}
ALTER TABLE shop.events
    UPDATE page = '/quilts' WHERE page = '/blankets';
```

It finds every part that holds a matching row, and writes that part
out again. If the part has ten million rows and one of them matches,
it still copies ten million.

Mutations are fine for a big correction, once in a while. They are
terrible as a habit. They also take their time, working quietly in the
background. For a while, some parts are new and some old, and a
question may see a mixture.

## Crossing it out

There is a gentler way to delete. Take a pencil, and cross the row
out. It's still on the page, but everybody knows to skip it. Next time
the page is copied for some other reason, leave the crossed-out rows
behind.

That is what the ordinary `DELETE` does:

```{.sql .hide}
CREATE TABLE shop.copy AS shop.events
ENGINE = MergeTree ORDER BY (event_type, event_time)
SETTINGS enable_block_number_column = 1,
         enable_block_offset_column = 1;
INSERT INTO shop.copy SELECT * FROM shop.events;
```

```sql
DELETE FROM shop.copy WHERE user_id = 7;

SELECT count() AS visits
FROM shop.copy
WHERE user_id = 7;
```

Goodbye, customer 7. (We're working on a copy. They will be back.)

This is called a **lightweight delete**. It's right for forgetting a
customer, or clearing up a small mess. Remember, though, that the rows
are still on the disk until the next merge. If the law says they must
be *gone*, keep that in mind.

## A sticky note

For changing a value, the newest tool is a sticky note. ClickHouse
leaves the page alone, and sticks a small note on it that says "this
word is now that one". Anybody reading the page reads the note too. At
the next merge, the change is copied in and the note is thrown away.

You write it as an ordinary `UPDATE`. Customer 10 has spent 153, and
has sent back a lumpy blanket. Let's return half the money:

```sql
UPDATE shop.copy SET revenue = revenue / 2
WHERE user_id = 10 AND event_type = 'purchase';

SELECT sum(revenue) AS spent
FROM shop.copy
WHERE user_id = 10;
```

```{.sql .hide}
DROP TABLE shop.copy;
```

This is a **lightweight update**, and the notes are called **patch
parts**. It needs two settings turned on when the table is made,
because ClickHouse must be able to say exactly which row each note
belongs to. They are `enable_block_number_column` and
`enable_block_offset_column`.

A few notes cost nothing much. A page covered in them is hard to read.
So this suits small corrections, and not a constant stream.

## Emptying the drawer

Chapter 4 had a chest of drawers: partitions, perhaps one for each
month. If what you want to delete happens to be exactly one drawer,
nothing beats it:

```{.sql .norun}
ALTER TABLE shop.events_by_month DROP PARTITION 202601;
```

It takes no time at all, whether the drawer holds ten rows or ten
billion. ClickHouse just forgets the files.

You can swap a drawer, too. Suppose March's numbers were all wrong.
Build a correct March in a spare table. Take your time and check it.
Then use `REPLACE PARTITION` to swap it in at a stroke. Nobody ever
sees a half-mended March.

## Best before

Often you know, the moment you save something, how long you will want
it. Last week's page views are interesting. Page views from four years
ago are clutter.

So write a best-before date on the table. ClickHouse calls it a
**TTL**, for "time to live". It throws old rows away while it's
merging, without being asked:

```{.sql .hide}
CREATE TABLE shop.short (event_time DateTime('UTC'), page String)
ENGINE = MergeTree ORDER BY event_time
TTL event_time + INTERVAL 30 DAY;
INSERT INTO shop.short VALUES
    ('2026-01-05 22:00:00', '/tea'),
    ('2099-01-05 22:00:00', '/lamps');
OPTIMIZE TABLE shop.short FINAL;
```

```{.sql .norun}
CREATE TABLE shop.short (
    event_time DateTime('UTC'), page String
) ENGINE = MergeTree ORDER BY event_time
TTL event_time + INTERVAL 30 DAY;
```

We put two rows in this one. The first is from January 2026, long past
its date. The second claims to be from 2099:

```sql
SELECT * FROM shop.short;
```

```{.sql .hide}
DROP TABLE shop.short;
```

Only the visitor from the future is left.

A TTL can be subtler than that. It can move old rows to a cheaper
disk, instead of deleting them. It can blank out one column, such as a
customer's address, and keep the rest. It can even replace a day of
detail with a single line of totals.

## Better not to change at all

The best way to change your mind is the one from chapter 10. Don't.
Write down the new fact beside the old one, and let the newest win.

Quite often there isn't even a conflict. When an order is sent out, it
is tempting to find the order's row and change it from "paid" to
"sent". But being sent is a new thing that happened. Give it a new
row. The old one is still true: the order *was* paid, on Tuesday. Now
you have the whole story, and no edits.

Here is the whole toolbox:

| To do this | Use |
|---|---|
| Record something that changes a lot | a new row, newest wins |
| Forget one customer | `DELETE` |
| Fix a few values | `UPDATE` |
| Fix a great many values | `ALTER TABLE ... UPDATE` |
| Remove a whole month | `DROP PARTITION` |
| Throw things out by age | TTL |

## Summary

- A **mutation** rewrites whole parts. Use it rarely.
- `DELETE` crosses rows out, and `UPDATE` adds a note. Both are light,
  and merges finish the job.
- Dropping a partition is instant.
- A **TTL** throws out old rows by itself.
- Best of all, add new rows instead of changing old ones.

## Exercises

1. A table has three years of logs, with one partition for each month.
   What is the cheapest way to delete the first year?
2. You `DELETE` a million rows, and the disk is no emptier. Why?
3. Which tool would you use to keep security camera events for 90
   days?
4. A table has a `status` column that changes five times for every
   order. How could you design it so that nothing is ever edited?
