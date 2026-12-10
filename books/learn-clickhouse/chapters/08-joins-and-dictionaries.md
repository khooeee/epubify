# Joins and Dictionaries

The shop has a second table. `shop.users` has a row for each of its
fifty thousand customers: their age, when they signed up, and whether
they are a basic, silver or gold member.

Who spends more, basic members or gold ones? The spending is in one
table and the membership is in the other. Bringing them together is
called a **join**.

## A first join

```sql
SELECT u.tier, count() AS orders, sum(e.revenue) AS earned
FROM shop.events AS e
JOIN shop.users AS u ON e.user_id = u.user_id
WHERE e.event_type = 'purchase'
GROUP BY u.tier
ORDER BY earned DESC;
```

Read `ON` as "match them up where". For each event, ClickHouse finds
the customer with the same number, and sets the two rows side by
side.

Basic members earn the shop three times as much as gold ones. But
there are three times as many of them. Person for person, gold members
spend no more than anyone else. The shop might want to think again
about gold.

## The card index

It helps to know how that works, because joins are where ClickHouse
most often surprises people.

Imagine you have to write a membership level on each of ten thousand
receipts, and the memberships are in a filing cabinet across the room.
You could walk to the cabinet ten thousand times. Or you could walk
over once, copy all the memberships onto a set of cards, and bring the
cards back to your desk. Then each receipt only takes a glance.

ClickHouse does the second. It reads one table into memory as a
lookup, then runs through the other, checking each row against it.
This is a **hash join**. The table in memory is the one that matters:
**it has to fit**.

So make the lookup from the small table, and the long run from the big
one. Traditionally, ClickHouse put the table on the right into memory,
so people learned to write the small table second. Newer versions work
out which is smaller and swap them for you. Writing the small one
second is still good manners.

If both tables are huge, there are slower kinds of join that spill to
disk. `grace_hash` is the one to try.

## Missing matches

What if a receipt has no matching card? A plain `JOIN` drops it. A
`LEFT JOIN` keeps it, and leaves the other side blank.

But remember from chapter 3 that ClickHouse doesn't care for blanks.
It fills in an ordinary 0 or an empty word instead. A customer with
no record would seem to be zero years old. If that matters, change
the setting `join_use_nulls` to 1, and you get proper blanks.

Sometimes you only want to know if there's a match at all. Then you
don't need a join. `IN` is enough:

```sql
SELECT count() AS just_looking
FROM shop.users
WHERE user_id NOT IN (
    SELECT user_id FROM shop.events
    WHERE event_type = 'purchase'
);
```

More than a third of the shop's customers have never bought a thing.

## What was true at the time?

Here is a harder problem. Memberships change. Suppose customer 7
became a silver member in February, and gold in the middle of March:

```{.sql .hide}
CREATE TABLE shop.tiers (
    user_id UInt32, since DateTime('UTC'), tier String
) ENGINE = MergeTree ORDER BY (user_id, since);
INSERT INTO shop.tiers VALUES
    (7, '2025-02-08 00:00:00', 'basic'),
    (7, '2026-02-01 00:00:00', 'silver'),
    (7, '2026-03-15 00:00:00', 'gold');
```

```sql
SELECT since, tier FROM shop.tiers;
```

What were they *when they bought each thing*? There is no row that
matches exactly. Nobody signs up and shops in the same second. What
you want is the last change before each purchase.

That is an **ASOF join**, as in "as of that moment":

```sql
SELECT e.event_time, e.page, t.tier
FROM shop.events AS e
ASOF JOIN shop.tiers AS t
    ON e.user_id = t.user_id AND e.event_time >= t.since
WHERE e.user_id = 7 AND e.event_type = 'purchase'
ORDER BY e.event_time;
```

```{.sql .hide}
DROP TABLE shop.tiers;
```

Basic when they bought the socks. Gold by the time they got the
pillow. The `>=` is what makes it work. For each purchase, ClickHouse
looks back to the nearest change.

Prices, exchange rates, addresses: anything that changes over time
can be matched this way.

## Keeping the cards on your desk

In our first join, ClickHouse copied fifty thousand memberships onto
cards, used them once, and threw them away. Ask again, and it copies
them all again. If you ask a hundred times a day, it would be better
to leave the cards on the desk.

That is a **dictionary**. You tell ClickHouse which table to copy, and
how often to check for changes. It keeps the copy in memory, ready:

```sql
CREATE DICTIONARY shop.members (user_id UInt32, tier String)
PRIMARY KEY user_id
SOURCE(CLICKHOUSE(TABLE 'users' DB 'shop'))
LAYOUT(FLAT())
LIFETIME(MIN 300 MAX 600);
```

The last line says to refresh it every five to ten minutes. `FLAT` is
one way of arranging the cards. It suits plain numbers like ours, and
there are other layouts for other kinds of key.

Now a lookup is a single function, with no join in sight:

```sql
SELECT dictGet('shop.members', 'tier', user_id) AS tier,
    sum(revenue) AS earned
FROM shop.events
GROUP BY tier
ORDER BY earned DESC;
```

```{.sql .hide}
DROP DICTIONARY shop.members;
```

The same totals as before. Dictionaries can also be filled from a
file, a web address, or a database such as PostgreSQL.

## Or just write it down

There is one more way, and it's often the best. If you will always
want to know a customer's membership, write it in the events table as
each event arrives. The table gets wider. But a column nobody asks for
costs nothing to ignore, and a column full of "gold" and "basic"
squeezes to almost nothing.

Books about databases teach you never to write the same thing twice.
In ClickHouse, it is usually fine. The fastest join is the one you
never do.

## Summary

- A hash join copies one table into memory. Make it the small one.
- Unmatched rows get 0 or an empty word, unless you set
  `join_use_nulls`.
- Use `IN` when you only need to know whether there's a match.
- `ASOF JOIN` finds what was true at a given moment.
- A dictionary keeps a small table in memory, ready for lookups.
- Often the simplest answer is to store the value in both places.

## Exercises

1. You join a table of a billion visits to a table of two hundred
   countries. Which should be in memory?
2. A report says some customers are zero years old. What happened?
3. You have a table of orders in many currencies, and a table of
   exchange rates that change every hour. Which kind of join helps?
4. Would a dictionary suit a table of 20 warehouses? What about a
   table of a billion visits?
