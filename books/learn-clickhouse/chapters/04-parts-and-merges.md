# Parts and Merges

We said every table keeps its rows sorted. That raises a puzzle. New
rows arrive all day, in whatever order they like. How can a table stay
sorted without being rearranged every second?

The answer is the engine behind nearly every ClickHouse table. It is
called **MergeTree**, and it works the way you might sort a lot of
playing cards.

## Small sorted piles

Suppose friends keep handing you cards, and you must keep them in
order. You could slide each new card into the right place in one huge
deck. With a million cards, finding each place and shuffling the rest
along would never end.

Here is a lazier way. When a friend gives you a handful, sort that
handful and put it down as a small pile. Leave it alone. When you have
a quiet moment, take two piles and combine them.

Combining sorted piles is easy. Look at the top card of each, take the
smaller, and repeat. You never have to search.

ClickHouse does exactly this. Each batch of rows you insert is sorted
and written to disk as a small pile, called a **part**. Later, when it
has a quiet moment, it combines parts into bigger ones. That is a
**merge**.

## Watching it happen

Let's keep a tiny list of lamps, add to it three times, and then look
at the parts:

```sql
CREATE TABLE shop.lamps (id UInt32, colour String)
ENGINE = MergeTree ORDER BY id;
INSERT INTO shop.lamps VALUES (1, 'red'), (5, 'blue');
INSERT INTO shop.lamps VALUES (3, 'green');
INSERT INTO shop.lamps VALUES (1, 'gold'), (4, 'white');
SELECT name, rows FROM system.parts
WHERE table = 'lamps' AND active ORDER BY name;
```

Three inserts made three parts.

In a while ClickHouse would merge these by itself. We are impatient,
so we ask:

```sql
OPTIMIZE TABLE shop.lamps FINAL;

SELECT name, rows
FROM system.parts
WHERE table = 'lamps' AND active;
```

One part, five rows. Its name tells its story. `all_1_3_1` means it
holds batches 1 to 3, and has been merged once.

In real life, leave `OPTIMIZE` alone. ClickHouse merges on its own,
and it is better at choosing the moment than you are.

## Parts never change

Here is the rule that explains most of ClickHouse's habits: **once a
part is written, it is never changed**. A merge doesn't edit the old
parts. It writes a new one, and throws the old ones away afterwards.

That sounds wasteful, but it buys a great deal:

- **Nobody waits.** A question can read the old parts in peace while a
  merge builds the new one.
- **Nothing is half-done.** If the power fails during a merge, the old
  parts are still there.
- **Everything packs tightly.** A column that will never change can be
  squeezed hard, with no gaps left for later.

It also explains the weakness from chapter 1. To change one row, you
must deal with the whole part it lives in. Chapter 12 shows how.

## Sorted doesn't mean unique

Look at what is in our list now:

```sql
SELECT * FROM shop.lamps;
```

```{.sql .hide}
DROP TABLE shop.lamps;
```

There are two lamps with the id 1. In many databases, the column you
sort by must be unique, and a second 1 would be refused. ClickHouse
doesn't mind. To check for a duplicate, it would have to search all
the parts on every insert, and that would spoil the laziness that
makes inserts so quick.

So `ORDER BY` means sorted, and nothing more. If you need only one row
for each id, chapter 10 has an engine for that.

## Not too many piles

Lazy card sorting goes wrong in one way. If your friends hand you cards
one at a time, you end up with a thousand piles of one card. You could
spend all evening combining them, and never catch up. And if somebody
asks you for the seven of hearts, you must look through every pile.

ClickHouse has the same problem. It likes one insert of a hundred
thousand rows far more than a hundred thousand inserts of one. Chapter
9 is about keeping it happy.

## Drawers

Sometimes you want to keep some piles apart. Think of a chest with one
drawer for each month. January's cards never mix with February's. At
the end of the year you can pull out January's drawer and empty it,
all in one go.

ClickHouse calls these drawers **partitions**. You add them when you
create the table:

```{.sql .norun}
CREATE TABLE shop.events_by_month (...)
ENGINE = MergeTree
PARTITION BY toYYYYMM(event_time)
ORDER BY (event_type, event_time);
```

Parts in different partitions are never merged together. Emptying a
drawer is nearly instant, however full it is:

```{.sql .norun}
ALTER TABLE shop.events_by_month DROP PARTITION 202601;
```

Partitions are for housekeeping, not for speed. The index in the [next
chapter](#chapter-5) handles speed. And beware of too many drawers. A drawer for
each day, kept for ten years, is thousands of drawers with a few
cards in each, and we are back to too many piles. A drawer for each
month is plenty. Many tables need none.

## Summary

- Each insert writes a small, sorted **part**.
- **Merges** quietly combine small parts into bigger ones.
- Parts never change once written. That keeps reading fast and safe,
  and makes editing hard.
- `ORDER BY` sorts rows. It doesn't make them unique.
- **Partitions** keep groups of parts separate, so old data can be
  dropped at once. Use a few, or none.

## Exercises

1. Why is it easier to combine two sorted piles than to slide new
   cards into one big deck?
2. You insert twenty batches of rows, and an hour later find three
   parts. What happened?
3. A part is called `all_4_9_2`. What can you tell from its name?
4. Somebody suggests a partition for each customer, so one customer's
   data is easy to delete. What would go wrong?
