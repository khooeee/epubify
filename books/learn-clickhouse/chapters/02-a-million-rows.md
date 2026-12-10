# A Million Rows

Time to open the shop. In this chapter we meet ClickHouse itself,
give it a million rows, and ask it a few questions.

## One program, three jobs

ClickHouse is a single program. Download one file and you have all of
it. That file can do three jobs:

- **Server.** It runs all day, holds the data, and answers questions
  from anyone who connects.
- **Client.** It connects to a server and lets you type questions.
- **Local.** It skips the server entirely, and answers questions on
  your own machine, about your own files.

The server is what a company runs. The local version is what this
book ran, because it needs nothing else:

```{.bash .norun}
clickhouse local
```

Whichever job it is doing, you speak to it in SQL.

## The shop's notebook

Our shop keeps one long notebook. Every time something happens, it
writes a line: when it happened, which customer it was, what they did,
and which page they were on. In a database, that notebook is a table:

```{.sql .hide}
CREATE DATABASE shop;
```

```sql
CREATE TABLE shop.events (
    event_time DateTime('UTC'), user_id UInt32,
    event_type LowCardinality(String),
    country LowCardinality(String),
    device LowCardinality(String), page String,
    seconds UInt16, revenue Decimal(10, 2)
) ENGINE = MergeTree ORDER BY (event_type, event_time);
```

Read it as a list of names, each followed by the kind of value it
holds. `event_time` is a date and time. `user_id` is a number.
`event_type` is a word: `view`, `search`, `basket` or `purchase`.
`seconds` is how long they stayed, and `revenue` is what they paid.

The last line has two mysteries, `MergeTree` and `ORDER BY`. They are
the most important words here, and chapters 4 and 5 are about them.

Next, the shop had a busy winter. A million things happened in the
first ninety days of 2026:

```{.sql .hide}
INSERT INTO shop.events
WITH cityHash64(number, 3) % 100 AS dice,
     cityHash64(number, 6) % 10 + 1 AS shelf
SELECT
    toDateTime('2026-01-01 00:00:00', 'UTC')
        + (cityHash64(number, 1) % 90) * 86400
        + [0, 1, 7, 8, 12, 13, 17, 18,
           19, 20, 21, 21, 22, 22, 22, 23]
            [cityHash64(number, 9) % 16 + 1] * 3600
        + cityHash64(number, 13) % 3600 AS event_time,
    cityHash64(number, 2) % 50000 + 1 AS user_id,
    multiIf(dice < 70, 'view', dice < 85, 'basket',
            dice < 95, 'search', 'purchase') AS event_type,
    ['US', 'US', 'US', 'GB', 'DE', 'IN', 'BR', 'JP']
        [cityHash64(user_id, 4) % 8 + 1] AS country,
    ['desktop', 'mobile', 'mobile', 'tablet']
        [cityHash64(number, 5) % 4 + 1] AS device,
    ['/pillows', '/pillows', '/pillows', '/blankets', '/blankets',
     '/lamps', '/lamps', '/tea', '/socks', '/clocks'][shelf] AS page,
    cityHash64(number, 7) % 600 AS seconds,
    if(event_type = 'purchase',
       [24, 24, 24, 59, 59, 35, 35, 6.5, 9, 28][shelf]
           * (cityHash64(number, 8) % 3 + 1), 0) AS revenue
FROM numbers(1000000);

CREATE TABLE shop.users (
    user_id UInt32, signup_date Date, tier LowCardinality(String),
    age UInt8, email String
) ENGINE = MergeTree ORDER BY user_id;

INSERT INTO shop.users
SELECT
    number + 1,
    toDate('2025-01-01') + cityHash64(number, 10) % 365,
    ['basic', 'basic', 'basic', 'silver', 'gold']
        [cityHash64(number, 11) % 5 + 1],
    18 + cityHash64(number, 12) % 50,
    concat('user', toString(number + 1), '@example.com')
FROM numbers(50000);
```

```sql
SELECT event_type, count() AS events
FROM shop.events
GROUP BY event_type
ORDER BY events DESC;
```

That is our first answer. Most visits are people looking. One in
twenty ends in a purchase.

## How to read a question

If your SQL is rusty, here is all you need. Read that query from the
middle outwards:

- `FROM shop.events` says which table to read.
- `GROUP BY event_type` sorts the rows into piles, one for each type.
- `count()` counts the rows in each pile.
- `ORDER BY events DESC` puts the biggest pile first.

A `WHERE` line, when there is one, throws rows away before the piles
are made. Almost every question in this book has that shape: keep some
rows, make piles, and boil each pile down to a number.

The clever part is hidden. Our table has eight columns, and that
query read one of them.

## What sells best?

Here is a question with a surprise in it. For each page, how many
things were sold, and how much did they earn?

```sql
SELECT page, count() AS sold, sum(revenue) AS earned
FROM shop.events
WHERE event_type = 'purchase'
GROUP BY page
ORDER BY earned DESC;
```

Pillows sell the most, by a long way. But blankets cost more, so
blankets earn the most. If we had only counted, we would have missed
it.

## When are people awake?

One more. At what time of day is the shop busiest?

```sql
SELECT toHour(event_time) AS hour, count() AS events
FROM shop.events
GROUP BY hour
ORDER BY events DESC
LIMIT 3;
```

Ten at night. It makes sense. That is when people lie in bed, wishing
they had a better pillow.

## Meet customer 7

Customers are numbered. We will follow one of them through the book.
Here are the things customer 7 has bought:

```sql
SELECT event_time, page, revenue
FROM shop.events
WHERE user_id = 7 AND event_type = 'purchase'
ORDER BY event_time;
```

Socks in January. Then, one night in March, at seventeen minutes to
one in the morning, a pillow. In between, customer 7 visited the
pillow page three times and went away again. We will find out more
about those weeks in chapter 7.

## The database that watches itself

One last thing. ClickHouse keeps notes about itself, and stores them
in tables too. They live in a database called `system`, and you can
question them like any other.

How much room does our million rows take up?

```sql
SELECT
    sum(rows) AS rows,
    formatReadableSize(sum(data_compressed_bytes)) AS on_disk
FROM system.parts
WHERE table = 'events' AND active;
```

A million rows, in about the space of a few photos. When you wonder
what ClickHouse is doing, the answer is usually in a `system` table.

## Summary

- ClickHouse is one program that can be a server, a client, or a
  local tool. You talk to it in SQL.
- Our shop's table, `shop.events`, holds a million rows, one for each
  thing a customer did.
- Most analytical questions have one shape: keep some rows, make
  piles, boil each pile down to a number.
- Tables in the `system` database describe ClickHouse itself.

## Exercises

1. How many of the table's eight columns does the "what sells best?"
   query read?
2. The shop would like to know which country buys the most tea. Which
   rows would you keep, and how would you make the piles?
3. Pillows sold the most and blankets earned the most. What does that
   tell you about asking only one question?
