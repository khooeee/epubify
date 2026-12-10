# Asking Questions

You already know the shape of an analytical question: keep some rows,
make piles, boil each pile down. This chapter is about the boiling
down. Functions that do it are called **aggregate functions**, and
ClickHouse has hundreds. A handful cover nearly everything.

## Several questions in one pass

The shop wants to know how many page views turn into orders. That
needs two counts: one of views, and one of purchases. You could ask
twice. But each question reads a million rows, so it is better to
count both on the way past:

```sql
SELECT
    countIf(event_type = 'view') AS views,
    countIf(event_type = 'purchase') AS orders,
    round(100 * orders / views, 1) AS percent
FROM shop.events;
```

About seven orders for every hundred views.

Two things are worth noticing. `countIf` counts only the rows that
pass a test. The `If` is a **combinator**, a small word you can stick
on the end of any aggregate function. `sumIf` adds up only some rows.
`avgIf` averages only some.

And the third line uses `orders` and `views`, the names we had just
made up. Most databases won't let you do that. ClickHouse lets you use
a name anywhere, as soon as you have invented it.

## The trouble with averages

How much does a typical order come to? The obvious tool is the
average. But a few big orders can drag an average upwards, the way one
billionaire walking into a café makes everyone inside rich, on
average.

A **quantile** is more honest. Line the orders up from smallest to
largest and walk along the line. Halfway along is the middle order,
also known as the median. Ninety-five per cent of the way along is a
very big one:

```sql
SELECT
    round(avg(revenue), 2) AS average,
    quantile(0.5)(revenue) AS middle,
    quantile(0.95)(revenue) AS big
FROM shop.events
WHERE event_type = 'purchase';
```

The two sets of brackets look odd. The first says *which* quantile.
The second says *of what*.

Quantiles matter most for speed. If a web site's average page takes
half a second, that sounds fine. If its 95th percentile is nine
seconds, then one visit in twenty is miserable, and the average was
hiding it.

## Counting without remembering everyone

Here is a harder question than it looks. How many *different*
customers visited?

Counting rows is easy. Counting different things means remembering
which you have already seen. For a billion visitors, you would have
to remember a billion names.

There is a lovely trick for this. Give every visitor a ticket with a
random number on it, worked out from their name, so that the same
person always gets the same ticket. Now only remember tickets that
end in 00.

About one ticket in a hundred ends that way. So if, at the end of the
day, you have 50 different tickets in your hand, there were about
5,000 different visitors. You remembered fifty of them.

That is roughly how `uniq` works. Its slower sister, `uniqExact`,
remembers everyone. Let's count the different pairs of customer and
page:

```sql
SELECT
    uniq(user_id, page) AS about,
    uniqExact(user_id, page) AS exactly
FROM shop.events;
```

They differ by a quarter of one per cent. On a million rows, either
is quick. On a hundred billion, `uniqExact` may run out of memory,
while `uniq` hardly notices.

This is a theme in ClickHouse. Being almost right is often a hundred
times cheaper than being exactly right. Ask for exact when it's money.
Otherwise, about is usually plenty.

## The latest of each

Where was each customer last seen? In ordinary SQL this is a riddle.
You must find each customer's latest time, and then go back to find
which row it belonged to.

ClickHouse has a function for it. `argMax(a, b)` means "give me `a`
from the row where `b` is largest":

```sql
SELECT
    user_id,
    argMax(page, event_time) AS last_page,
    max(event_time) AS last_seen
FROM shop.events
WHERE user_id IN (5, 6, 7)
GROUP BY user_id ORDER BY user_id;
```

Read it as "the page at the latest time". Customer 7 was looking at
tea. You will see `argMax` again in chapter 10, where it solves a
different problem.

## The best few of each

`LIMIT 2` gives you the first two rows of an answer. `LIMIT 2 BY
month` gives you the first two for *every* month. Here are the top
earners each month:

```sql
SELECT toStartOfMonth(event_time) AS month,
    page, sum(revenue) AS earned
FROM shop.events
GROUP BY ALL
ORDER BY month, earned DESC
LIMIT 2 BY month;
```

Blankets, then pillows, every time.

`GROUP BY ALL` is a small kindness. It means "make piles from
everything I haven't boiled down", and saves you listing the columns
twice.

## Don't paste, pass

One piece of safety before bed. Suppose a web page asks people for a
country, and builds a question out of whatever they type. Sooner or
later somebody will type a piece of SQL instead, and your database
will obey it.

Never paste what people type into a question. Leave a labelled gap,
and pass the value separately:

```sql
SET param_place = 'JP';

SELECT count() AS visits
FROM shop.events
WHERE country = {place:String};
```

The gap says what it is called and what type it must be. Whatever goes
in is treated as a plain value, and never as SQL.

## Summary

- Adding `If` to an aggregate function counts only the rows that pass
  a test, so one pass can answer many questions.
- Quantiles describe what is typical better than averages do.
- `uniq` and friends are nearly right, and very cheap.
- `argMax(a, b)` finds the latest, or largest, of each group.
- `LIMIT n BY` keeps the best few of each group.
- Pass values typed by people as parameters.

## Exercises

1. Nine people in a café earn $30,000 a year, and one earns a
   million. Would the average or the median tell you more about them?
2. In the ticket trick, why must the same person always get the same
   ticket?
3. You keep only tickets that end in 0, and finish the day holding 80
   different ones. About how many visitors were there?
4. How would you find the first page each customer ever looked at?
