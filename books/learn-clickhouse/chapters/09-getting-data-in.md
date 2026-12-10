# Getting Data In

ClickHouse can take in millions of rows a second, as long as you hand
them over the way it likes. Hand them over the wrong way, and a much
smaller number will bring it to its knees. The difference is one
word: **batches**.

## One letter or one sack

Remember chapter 4. Every insert makes a part, which is a small sorted
pile on the disk. Merges combine the piles later.

Now think about the post. One sack holding a hundred thousand letters
is easy to deal with: sort it once, put it away. A hundred thousand
envelopes arriving one by one is a nightmare. You never sit down. You
are forever opening the door.

So:

- One insert of 100,000 rows makes one part. Easy.
- 100,000 inserts of one row make 100,000 parts. The merges can't
  keep up, and every question must look in every pile.

If it gets bad enough, ClickHouse defends itself. These are the
limits:

```sql
SELECT name, value
FROM system.merge_tree_settings
WHERE name IN ('parts_to_delay_insert',
               'parts_to_throw_insert');
```

Above the first number of parts in one partition, it slows inserts
down on purpose, to let the merges catch up. Above the second, it
refuses, with an error that every ClickHouse user meets sooner or
later: **Too many parts**. It isn't telling you to buy a bigger
machine. It is telling you to send sacks.

A good rule is at least a thousand rows at a time, and about one
insert a second.

## Let the porter do it

What if you can't send sacks? Perhaps your rows come from ten thousand
thermometers, each with one number to report.

Then let the server collect them. With **asynchronous inserts**,
ClickHouse acts like a hotel porter. The porter takes each letter and
drops it in a sack by the door. When the sack is full, or a moment has
passed, the sack goes inside. Ten thousand little inserts become one
part.

Recent versions do this without being asked:

```sql
SELECT name, value
FROM system.settings
WHERE name IN ('async_insert', 'wait_for_async_insert');
```

The second setting is about trust. When it is 1, the porter doesn't
say "got it" until the sack is safely inside. When it is 0, the porter
says "got it" at once, and you walk away. That is quicker. But if the
power fails while the sack is still by the door, those letters are
gone, and nobody knows. Leave it at 1.

## Reading a file

Much data starts life as a file. ClickHouse can read a file as if it
were a table, without loading it first. Suppose the warehouse sends
the shop a list:

```{.sql .hide}
INSERT INTO FUNCTION file('/tmp/stock.csv', 'CSVWithNames')
SELECT arrayJoin(['pillows', 'blankets', 'lamps']) AS item,
       length(item) * 40 AS left
SETTINGS engine_file_truncate_on_insert = 1;
```

```sql
SELECT * FROM file('/tmp/stock.csv');
```

Nobody told ClickHouse what was in that file. It looked at the first
line, guessed the columns, and got on with it.

`file` is called a **table function**. There are others like it. `url`
reads from a web address. `s3` reads from Amazon's storage, and can
read a thousand files at once if you use a star in the name. And since
each of them is just a table, loading is nothing more than copying
from one table to another:

```{.sql .norun}
INSERT INTO shop.events
SELECT * FROM s3('https://bucket.example/2026-*.parquet');
```

## Don't trust a guess

Guessing is handy when you are exploring. It isn't good enough for a
table you mean to keep. Here is what ClickHouse thought of the
warehouse's file:

```sql
DESCRIBE file('/tmp/stock.csv')
SETTINGS describe_compact_output = 1;
```

It is being careful. It doesn't know if the next file will have blanks
in it, so it allows them. It doesn't know how large the numbers get,
so it picks a big type. Chapter 3 would have chosen something much
smaller.

So make your table first, with types you picked yourself. Then load
the file into it. ClickHouse converts the values as they go in.

## Which kind of file?

If you can choose the format, it matters:

- **CSV** is a page of plain text with commas. Everything can read it.
  It's bulky and slow.
- **JSON lines** has one little labelled document on each line.
  Programs like it. It is bulky too, because the labels repeat on
  every line.
- **Parquet** is the receipts already cut into strips. It stores
  columns, squeezed, with their types written down.

Pick Parquet when you can. ClickHouse can read two columns from a
Parquet file and skip the rest, just as it does with its own tables.

## A stream that never ends

Some data never stops coming. Big companies often pass it through a
system called **Kafka**, which works like a conveyor belt. Programs
put messages on one end, and other programs take them off the other.

ClickHouse can stand at the belt. You make a special table with the
`Kafka` engine. It doesn't hold any rows. It is more like a pair of
hands, lifting messages off in batches. Then a small rule, called a
materialized view, puts each batch into a proper table. Chapter 11
explains those.

Another common stream is a copy of the shop's main database. Every
time a row changes in PostgreSQL, a message describes the change, and
ClickHouse writes it down. That is **change data capture**. Chapter 10
has the kind of table you want at the receiving end.

## Did it arrive?

Networks fail. You send a batch, and hear nothing back. Was it saved,
and only the reply got lost? Or did it never arrive? If you send it
again, you might save it twice.

For tables copied across several servers, ClickHouse solves this
neatly. It remembers a fingerprint of each recent batch. If the same
batch arrives again, it recognises it, says "got it", and does
nothing.

That leads to simple advice: **when in doubt, send it again, exactly
the same**. The same rows, in the same order. If you add three new
rows to the batch before trying again, the fingerprint changes, and
ClickHouse will treat it all as new.

On a table that isn't copied, fingerprints are off until you turn them
on with the setting `non_replicated_deduplication_window`.

## Summary

- Send rows in big batches. Too many small inserts make too many
  parts.
- **Asynchronous inserts** let the server do the batching. Keep
  `wait_for_async_insert` at 1.
- Table functions such as `file`, `url` and `s3` read outside data as
  if it were a table.
- Guessed types are fine for exploring. Choose your own for keeps.
- Prefer Parquet files. They are stored in columns too.
- If you're not sure a batch arrived, send exactly the same one again.

## Exercises

1. A program inserts 500 rows every second, one at a time. Give two
   ways to make ClickHouse happier.
2. With asynchronous inserts, why might somebody choose not to wait?
   When would that be a reasonable choice?
3. Why is Parquet a natural fit for ClickHouse?
4. An insert times out. Your program adds the newest rows to the
   batch, and tries again. What could go wrong?
