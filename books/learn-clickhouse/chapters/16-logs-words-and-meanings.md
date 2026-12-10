# Logs, Words and Meanings

ClickHouse was made for neat tables of neat facts. But the world is
untidy. This last chapter is about three kinds of messier data: notes
with no fixed shape, plain writing, and meaning itself.

These features are newer than the rest of the book. Expect them to
keep changing.

## Notes of any shape

The shop's computers write little notes about what they are doing.
Each has different things to say:

```{.sql .hide}
CREATE TABLE shop.notes (note JSON)
ENGINE = MergeTree ORDER BY tuple();
INSERT INTO shop.notes FORMAT JSONEachRow
{"note": {"from": "till", "ms": 12}}
{"note": {"from": "till", "ms": 950, "error": "card refused"}}
{"note": {"from": "search", "words": {"first": "feather"}}}
```

```json
{"from": "till", "ms": 12}
{"from": "till", "ms": 950, "error": "card refused"}
{"from": "search", "words": {"first": "feather"}}
```

How would you make a table for that? Which columns should it have? By
tomorrow, somebody will have invented a new one.

ClickHouse has a type called **`JSON`** for this. You make one column,
and pour the notes in. Behind the scenes, each label gets a little
column of its own, made the first time it's seen. You read them with
dots:

```sql
SELECT note.from, note.ms, note.error
FROM shop.notes;
```

```{.sql .hide}
DROP TABLE shop.notes;
```

Labels that a note doesn't have come back as `NULL`. And because each
label is really a column, reading `note.ms` doesn't read the rest. You
get the freedom of a scribbled note and the speed of a table.

When one label turns out to matter, promote it. Give it a proper
column, with a proper type, and perhaps a place in the sorting key.

## Finding a word

The shop has half a million reviews. Somewhere in there, a few people
say that their bed squeaks. Which?

You could search every review for the word. ClickHouse is quick enough
that this often works. But there's a better way, and you've seen it at
the back of many books: an index. *Squeaks: pages 8, 50, 93.*

A **text index** is exactly that. For each word, it lists the granules
where the word appears:

```sql
CREATE TABLE shop.reviews (
    id UInt32, words String,
    INDEX by_word words
        TYPE text(tokenizer = 'splitByNonAlpha')
) ENGINE = MergeTree ORDER BY id;
```

```{.sql .hide}
INSERT INTO shop.reviews
SELECT number,
    concat(['soft', 'warm', 'lovely'][number % 3 + 1], ' ',
           ['clock', 'blanket', 'lamp', 'pillow'][number % 4 + 1],
           if(number % 50000 = 7, ' but the bed squeaks', ''))
FROM numbers(500000);
OPTIMIZE TABLE shop.reviews FINAL;
```

The *tokenizer* is the rule for cutting writing into words. This one
cuts wherever there is something that isn't a letter or a number. Now
we can look:

```sql
SELECT id, words
FROM shop.reviews
WHERE hasToken(words, 'squeaks')
ORDER BY id LIMIT 3;
```

```{.sql .hide}
DROP TABLE shop.reviews;
```

There are ten in all, hidden among the five hundred thousand. The
index took ClickHouse straight to the right granules.

Looking for rare words in a mountain of writing is what most people
want from a log system, and this is why more and more of them are
built on ClickHouse.

## Finding a meaning

Word search has a weakness. Look for "cosy" and you'll miss the
blanket that somebody called "snug".

To a computer those are just different letters. But there are programs
that read a piece of writing and turn it into a list of numbers, in
such a way that *similar meanings get similar numbers*. The list is
called an **embedding**. Real ones have hundreds of numbers, and
nobody can say what each is for.

Let's make a pretend one with three numbers, which we *can* name. How
soft is it? How bright? How loud?

```{.sql .hide}
CREATE TABLE shop.things (
    name String, feel Array(Float32)
) ENGINE = MergeTree ORDER BY name;
INSERT INTO shop.things VALUES
    ('pillow', [0.9, 0.1, 0.0]), ('blanket', [0.7, 0.2, 0.0]),
    ('lamp', [0.1, 0.9, 0.0]), ('clock', [0.0, 0.3, 0.9]);
```

```sql
SELECT name, feel FROM shop.things ORDER BY name;
```

A customer wants "something cosy". We'll say that is very soft, a
little bright, and not at all loud: 0.9, 0.2, 0. Now find the things
whose numbers are nearest:

```sql
SELECT name,
    round(cosineDistance(feel, [0.9, 0.2, 0.0]), 3) AS distance
FROM shop.things
ORDER BY distance, name;
```

```{.sql .hide}
DROP TABLE shop.things;
```

Blankets and pillows are close by. The clock is far away. We didn't
search for a word. We searched for a feeling.

That's **vector search**, and it's behind much of what people call AI.
For a few million things, ClickHouse can simply compare them all. For
more, there is a `vector_similarity` index, which finds things that
are *nearly* the nearest, very quickly. By now you'll recognise the
bargain: almost right, for far less work.

## Friends of ClickHouse

You won't often use ClickHouse alone. People draw its charts with
**Grafana** or **Metabase**. They tidy its tables with **dbt**. They
talk to it from Python, Java, Go and most other languages. And if you
want the whole engine inside a Python program, with no server at all,
there's a version called **chDB**.

To learn more, the official documentation is at
<https://clickhouse.com/docs>. But the best next step is to find some
data you care about, and ask it something.

## Goodnight

We began with a drawer of receipts, and cut them into strips. Nearly
everything since has been the same idea, over and over. Keep alike
things together. Sort them, so you know where to look. Do a little
work early, to save a lot later. Be roughly right when roughly will
do. And read as little as you possibly can.

It is a good way to run a database. It may also be a good way to end a
day.

Somewhere in the shop, it's ten at night, and customer 7 is looking at
lamps.

## Summary

- The **`JSON`** type stores notes of any shape, and gives each label
  a column of its own.
- A **text index** lists where each word appears, like the index in a
  book.
- An **embedding** turns meaning into numbers. **Vector search** finds
  the nearest ones.
- Read as little as you can.

## Exercises

1. Half the notes in a `JSON` column have a label called `customer`,
   and nearly every question uses it. What should you do?
2. Why does word search miss "snug" when you look for "cosy"?
3. In our three numbers for soft, bright and loud, what might a
   baby's rattle be? What would be near it?
4. Name one thing from this book that you'd tell a friend.
