# Small Types

Every column has a **type**, which says what kind of value it holds. In
most databases you pick a type that works and move on. In ClickHouse
it is worth choosing with care, because of one simple fact. A question
reads a whole column. If each value is half the size, there is half as
much to read.

So the rule of this chapter is short: **choose the smallest type that
fits**.

## Whole numbers

Whole-number types come in sizes. The number in the name is how many
bits each value takes:

| Type | Holds |
|---|---|
| `UInt8` | 0 to 255 |
| `UInt16` | 0 to 65,535 |
| `UInt32` | 0 to about 4 billion |
| `UInt64` | 0 to about 18 quintillion |

The `U` means unsigned, for numbers that are never negative. Drop the
`U` and you get types that can go below zero.

An age fits in a `UInt8`. Nobody stays on a web page for 65,000
seconds, so our `seconds` column is a `UInt16`. Using a `UInt64` for
an age would work, but each age would take eight times the space.

Be careful at the edges. If you force a number into a type that is too
small, it wraps around, like a clock going past midnight:

```sql
SELECT toUInt8(255) AS fits, toUInt8(256) AS wrapped;
```

## Money

Computers have two ways to store numbers with a fractional part.

**Floats** are fast but slightly wrong. They are fine for temperatures
and speeds. **Decimals** are exact, with a fixed number of digits after
the point. The difference shows up in the simplest sum:

```sql
SELECT
    0.1 + 0.2 AS floats,
    toDecimal32(0.1, 2) + toDecimal32(0.2, 2) AS decimals;
```

Nobody wants a shop that is wrong about money, even by that much. Our
`revenue` column is a `Decimal(10, 2)`: ten digits, two of them after
the point.

## Words that repeat

Text has the type `String`. It can be any length, and you never have to
say how long.

But look at our `country` column. It holds a million values, and only
six different ones. Writing "US" again and again seems silly.

A theatre cloakroom has the same problem. The attendant doesn't write
"long blue coat with a torn pocket" on every ticket. They hang the
coat up, and hand you a small number. The number is easy to carry. If
anyone needs to know about the coat, they look it up.

That is `LowCardinality(String)`. ClickHouse stores each different word
once, and fills the column with small numbers that point to them.
"Low cardinality" is the formal way to say "not many different
values".

Our table has a mistake in it. The `page` column is a plain `String`,
even though there are only six pages. Here is the same column stored
both ways:

```{.sql .hide}
CREATE TABLE shop.pages (
    plain String, small LowCardinality(String)
) ENGINE = MergeTree ORDER BY tuple();
INSERT INTO shop.pages SELECT page, page FROM shop.events;
OPTIMIZE TABLE shop.pages FINAL;
```

```sql
SELECT
    name,
    formatReadableSize(data_uncompressed_bytes) AS in_memory,
    formatReadableSize(data_compressed_bytes) AS on_disk
FROM system.columns
WHERE table = 'pages';
```

```{.sql .hide}
DROP TABLE shop.pages;
```

The small one is a fraction of the size, in both places. It is also
quicker to group by, because comparing two numbers is easier than
comparing two words.

Use it for countries, statuses, device names and the like. Once a
column has more than about ten thousand different values, the cloakroom
gets crowded, and a plain `String` is better. Email addresses, for
example, are all different.

## Days and moments

`Date` holds a day. `DateTime` holds a moment, down to the second.
`DateTime64` goes finer, for things like logs, where a thousandth of a
second matters.

Inside, a `DateTime` is just a count of seconds since the start of
1970. That makes it small and quick to sort. ClickHouse has dozens of
functions for turning moments into something friendlier. Rounding down
to the start of a week or month is the most useful:

```sql
SELECT
    toStartOfMonth(event_time) AS month,
    count() AS events
FROM shop.events
GROUP BY month
ORDER BY month;
```

One warning. A count of seconds has no time zone. ClickHouse adds one
only when it shows you the time. If you don't say which, it uses the
server's, and one day somebody will move the server. Always write the
zone into the type, as we did: `DateTime('UTC')`.

## Nothing at all

What if a value is missing? Many databases store a special blank called
`NULL`. ClickHouse columns don't allow it unless you ask. A missing
number becomes 0, and a missing word becomes an empty word.

You can ask, by wrapping the type: `Nullable(UInt8)`. But it isn't
free. ClickHouse keeps a second, hidden column that says which values
are blank, and has to read both.

So ask yourself if blank *means* something. A temperature of 0 and a
broken thermometer are very different, and that column should be
`Nullable`. For most columns, an ordinary 0 or empty word is fine.

## Bigger shapes

Some values aren't single things:

- **`Array(String)`** is a list of words, such as the tags on a photo.
- **`Map(String, String)`** is a set of named values, such as labels.
- **`Tuple(...)`** is a fixed group of values of different types.
- **`JSON`** is a whole document of nested values, and gets its own
  section in chapter 16.

Arrays turn out to be surprisingly useful. Chapter 7 uses them to
follow customers around the shop.

## Summary

- Questions read whole columns, so smaller types mean faster answers.
- Pick the smallest whole number that fits. Use `Decimal` for money.
- Use `LowCardinality(String)` for words that repeat.
- Always give a `DateTime` a time zone.
- Avoid `Nullable` unless blank really means something.

## Exercises

1. Which type would you pick for the number of pillows in an order?
   For the number of people in the world?
2. Would you use `LowCardinality` for a column of days of the week?
   For a column of phone numbers?
3. A column records how many minutes a customer slept last night. Most
   customers didn't say. Should it be `Nullable`?
4. Two servers in different cities show the same event at different
   times. What probably went wrong?
