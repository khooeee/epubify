# Why Columns

Most databases are good at finding one thing. Order 42. The email
address of one customer. ClickHouse is good at something else. It
answers questions about *everything at once*.

How much did we sell in each country last year? Which pages do people
leave soonest? Questions like these touch every row in a table. With
billions of rows, most databases would leave you waiting. ClickHouse
often answers before you have looked up.

This chapter is about the one idea that makes that possible.

## Two kinds of question

Picture a small shop that keeps every receipt in a drawer.

Some questions are about one receipt. What was in order 42? You open
the drawer, pull out one piece of paper, and read it from top to
bottom. Databases such as PostgreSQL and MySQL are built for this.
They keep each receipt whole, so it is quick to fetch and quick to
change. They are called **transactional** databases.

Other questions are about every receipt, but only one line of each.
How much have we earned? Now you must take out every receipt in the
drawer. On each one you read past the name, the address and the date,
just to find the price. Nearly all of that reading is wasted.

Databases built for the second kind of question are called
**analytical**. ClickHouse is one of them. Its trick is to store the
receipts in a different shape.

## Cut the receipts into strips

A transactional database stores one row after another:

```text
42, pillow,  24.00, US
43, blanket, 59.00, DE
44, tea,      6.50, JP
```

ClickHouse takes scissors to the receipts. It puts all the order
numbers in one pile, all the items in another, and all the prices in
a third:

```text
order:   42, 43, 44
item:    pillow, blanket, tea
price:   24.00, 59.00, 6.50
country: US, DE, JP
```

Nothing has been lost. The first value in each pile belongs to the
first order, the second to the second, and so on. But now the question
"how much have we earned?" needs only the `price` pile. The others
stay in the drawer.

Picture a house at night, where each column of windows is one column
of a table. Other databases turn on every light in the house to look
for one thing. ClickHouse lights a single column of windows and lets
the rest of the house sleep.

Real tables are wide. One with a hundred columns is ordinary. If your
question needs three of them, ClickHouse reads about 3% of the table.
A database that stores rows would read all of it.

## Neighbours look alike

Storing columns has a second benefit. Think about the pile of
countries. It says US, US, DE, US, JP, US, over and over. There are
only a few different values, so it can be squeezed very small, the
way "US, forty times" is shorter than writing it forty times.

On a whole receipt, a name sits next to a price, which sits next to a
date. Neighbours have nothing in common, and there is little to
squeeze. In a column, neighbours are always the same kind of thing.

This squeezing is called **compression**. It often makes data five or
ten times smaller. Reading from disk is usually the slowest part of
answering a question, so data that is ten times smaller is nearly ten
times quicker to read.

## Carry more at once

There is a third benefit. A simple program handles one row at a time:
pick it up, decide what to do, put it down, reach for the next. It is
like bringing the shopping in from the car one potato at a time.

ClickHouse uses bags. It works on thousands of values from a column in
one go. Modern processors love this. If numbers are lined up side by
side, a processor can add several of them in a single step. This is
called **vectorised execution**.

Then it shares the bags out. If your machine has eight cores, each one
takes some of the data and works out its own total. At the end,
ClickHouse adds the eight totals together.

## Skip what you can

The fastest reading is the reading you never do. ClickHouse keeps
every table sorted in an order you choose. If a table is sorted by
date, and you ask about Tuesday, it can jump straight to Tuesday.

This is the most important idea in the book, and it gets its own
[chapter](#chapter-5). For now, remember that ClickHouse saves work
twice. Columns let it skip most of the *width* of a table. Sorting lets it skip most
of the *length*.

## What you give up

Cutting receipts into strips has a price. To show you one whole order,
ClickHouse must collect a strip from every pile. To change one order,
it must find and rewrite all those strips.

So it is the wrong place for some things:

- Data that changes one row at a time, such as a shopping basket.
- Fetching single rows, thousands of times a second.
- Careful changes where every step must succeed together, such as
  moving money between two accounts.

That is why most companies use both kinds of database. PostgreSQL or
MySQL runs the shop. A copy of everything that happens flows into
ClickHouse, and ClickHouse answers the questions.

It was made for exactly this. ClickHouse began in 2009 at Yandex, to
count visits to web sites. The name is short for "clickstream data
warehouse". It became open source in 2016, and a company called
ClickHouse, Inc. now looks after it.

## Summary

- Transactional databases keep rows whole, to fetch and change one
  thing. Analytical databases answer questions about everything.
- ClickHouse stores each column separately, so a question reads only
  the columns it needs.
- Similar values sit together, so they compress well.
- Values are processed in large batches, across every core.
- Sorting lets ClickHouse skip most rows.
- The price is that single rows are slow to fetch and to change.

## Exercises

1. A table has 200 columns. A question needs three of them. Roughly
   how much of the table does ClickHouse read?
2. Why does a column of countries squeeze smaller than a whole
   receipt?
3. A hotel wants to know which guest is in room 12, and to move guests
   between rooms. Is ClickHouse a good choice? What question might
   the hotel ask ClickHouse instead?
