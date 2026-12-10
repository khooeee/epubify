# Following People

So far we have treated every row alone. But rows have an order. A
person looks at a pillow, thinks about it, and comes back in a week.
To see that, you have to put the rows in a line and follow along.

ClickHouse was built to count clicks, so it is unusually good at this.

## A journey in one value

Chapter 3 mentioned arrays: lists that fit inside a single value.
They are perfect for journeys. `groupArray` takes a pile of rows and,
instead of boiling it down to a number, strings the values into a
list:

```sql
SELECT groupArray(page) AS journey
FROM (
    SELECT page FROM shop.events
    WHERE user_id = 7 AND event_time >= '2026-03-01'
    ORDER BY event_time
);
```

There is customer 7's March, in one line. Lamps, tea, lamps. Then the
pillow at last. Then lamps and tea again.

The inner question puts the rows in order of time. The outer one
strings them together.

## Questions about a list

Once you have a list, there are functions to ask about it. Many take a
tiny rule, written with an arrow. `x -> x * 2` means "take `x`, and
give back twice as much":

```sql
WITH [3, 8, 2, 9] AS hours
SELECT
    arrayFilter(x -> x < 7, hours) AS short_nights,
    arrayMap(x -> x * 60, hours) AS minutes,
    arraySum(hours) AS total;
```

`arrayFilter` keeps the values that pass a test. `arrayMap` changes
each value. `arraySum` adds them up.

You can go the other way, too. `arrayJoin` takes a list and unpacks it
into rows, one for each value:

```sql
SELECT arrayJoin(['socks', 'tea', 'lamp']) AS item;
```

Rows into lists, lists into rows. It is worth lying still for a moment
to get that straight, because it's the key to a lot of clever SQL.

## The funnel

Every shop wants to know where people give up. Lots of people look.
Fewer put something in the basket. Fewer still pay. Drawn as a
picture, it is wide at the top and narrow at the bottom, so it is
called a **funnel**.

ClickHouse has a function for it, called `windowFunnel`. You tell it
the steps, in order, and how long people have to finish. It says how
many steps each person managed:

```{.sql .hide}
CREATE TABLE shop.progress ENGINE = MergeTree ORDER BY user_id AS
SELECT user_id, windowFunnel(604800)(
    event_time,
    event_type = 'view',
    event_type = 'basket',
    event_type = 'purchase') AS steps
FROM shop.events GROUP BY user_id;
```

```{.sql .norun}
windowFunnel(604800)(event_time,
    event_type = 'view',
    event_type = 'basket',
    event_type = 'purchase') AS steps
```

That first number is a week, counted in seconds. Work out `steps` for
every customer, then count how many reached each step:

```sql
SELECT steps, count() AS customers
FROM shop.progress
GROUP BY steps
ORDER BY steps;
```

```{.sql .hide}
DROP TABLE shop.progress;
```

Read it from the bottom. Within some week, 3,806 people looked, filled
a basket, and paid. Another 38,330 got as far as the basket. And 7,864
only looked.

The big drop is between the basket and the till. If this were your
shop, that is where you would look for the problem.

In most databases, a funnel takes a page of SQL. Here it is one
function, and it runs over a million rows in an instant.

## Days when nothing happened

Here is a subtle trap. Count customer 7's visits for each day in early
January, and you get rows for the days they visited. Days with no
visits simply aren't there. Draw that as a chart, and the line skips
over the gap as though nothing were missing.

`WITH FILL` puts the missing days back:

```sql
SELECT toDate(event_time) AS day, count() AS visits
FROM shop.events
WHERE user_id = 7 AND event_time < '2026-01-09'
GROUP BY day
ORDER BY day WITH FILL;
```

The third of January now has its zero. A zero is an answer, too.

## Looking along the line

The last tool is the **window function**. An ordinary aggregate boils
a pile down to one row. A window function keeps every row, and lets
each one look at its neighbours.

The classic use is a running total. How much had the shop earned so
far, by the end of each month?

```sql
SELECT month, earned,
    sum(earned) OVER (ORDER BY month) AS so_far
FROM (
    SELECT toStartOfMonth(event_time) AS month,
        sum(revenue) AS earned
    FROM shop.events GROUP BY month
);
```

The word `OVER` is what makes it a window. It means "for this row,
look along the line". With `ORDER BY month` inside, each row adds up
itself and everything before it.

Change what the row can see, and you get other things. Let it see the
last seven days, and you get a smooth average that hides the bumps.
Let it see only the row before, and you can measure how long someone
was away.

## Summary

- `groupArray` strings rows into a list. `arrayJoin` unpacks a list
  into rows.
- Array functions take small rules, such as `x -> x * 2`.
- `windowFunnel` says how far each person got through a set of steps.
- `WITH FILL` puts back the days when nothing happened.
- Window functions let each row look along the line at its
  neighbours.

## Exercises

1. What would `arrayFilter(x -> x > 5, [1, 6, 3, 9])` give you?
2. The shop shortens its funnel window from a week to a day. Will more
   people reach the last step, or fewer?
3. A chart of daily sales has a suspiciously smooth line over a week
   when the web site was down. What might have gone wrong?
4. You want each month's sales next to the sales of the month before.
   Which tool from this chapter would you use?
