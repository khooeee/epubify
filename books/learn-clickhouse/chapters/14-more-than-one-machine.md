# More Than One Machine

Everything in this book has run on one computer. You can go a long way
like that. A single large server can hold tens of terabytes and serve
a good-sized company for years.

So the first advice in a chapter about many machines is: don't. Not
yet. One machine is simple. Nothing gets lost between rooms if there's
only one room.

But there are two good reasons to add more. One is **safety**: if the
only machine breaks, the shop goes dark. The other is **size**: the
data no longer fits. They have different answers, and it helps to keep
them apart.

## Copies, for safety

Think of the shop's notebook. If it might be lost in a fire, you keep
a second copy in another building. Whenever you write in one, somebody
writes the same in the other.

In ClickHouse that is **replication**, and each copy is a **replica**.
You ask for it by using a different engine, with the word `Replicated`
on the front:

```{.sql .norun}
CREATE TABLE events (...)
ENGINE = ReplicatedMergeTree
ORDER BY (event_type, event_time);
```

You can write to any copy. There's no chief. The one you wrote to
makes a part, as usual, and then tells the rest, "I have a new part."
The others come and fetch it.

That means there's a short delay. Write a row to one copy, look
straight away in another, and it might not be there yet. It will be,
in a moment. ClickHouse chose speed over waiting.

Copies also share the reading. Three copies can answer three times as
many people.

## The notice board

How do the copies keep track of who has what? They need one place they
all agree on. It is a notice board in the corridor: "Part 41 is on
machine A. Part 42 is on machine B. B is busy merging 38 to 40, so
leave those alone."

That notice board is **ClickHouse Keeper**. It holds no rows, only
notes. But if it is lost, nobody knows what's going on, and the copies
refuse to accept new data. So the notice board has copies of its own.
Usually there are three, and any two must agree before a note goes up.
One can fail, and nothing stops.

## Pieces, for size

Copies don't make room. Every copy holds everything.

If the notebook is too big for the shelf, you must cut it up. Customers
A to M go in one book, and N to Z in another. Each piece is a
**shard**, and lives on its own machine.

Now a question needs to visit every shard. ClickHouse has a kind of
table for that, with the engine `Distributed`. It holds nothing. It is
a receptionist who knows where the books are:

```{.sql .norun}
CREATE TABLE all_events AS events
ENGINE = Distributed(
    our_cluster, shop, events, cityHash64(user_id));
```

Ask the receptionist a question, and it's passed along to every shard.
Each works out an answer for its own piece. The receptionist adds the
answers together and hands you the total.

And what of counting different people, which can't be added up? Each
shard hands back its handful of tickets, just as in chapter 11. It's
the same trick again.

Most large set-ups have both. Four machines might hold two shards,
with two copies of each.

## How to cut

The last line of that code, `cityHash64(user_id)`, decides which rows
go where. It scrambles the customer's number, and deals customers out
evenly.

Two things make a good cut:

- **Even pieces.** If you cut by country, one shard gets the whole of
  the United States, and works while the others doze.
- **Things used together stay together.** If all of a customer's rows
  are on one shard, questions about that customer can be answered in
  one place.

Cutting by customer does both. Think about it carefully, because
moving the pieces around later is slow work.

## A trap with joins

Here's the mistake everyone makes once. You cut the events into two
shards. You cut the customers into two shards as well, but by
something else. Then you join them.

Each shard, left to itself, joins its own events to its own customers.
But half the customers it needs are on the *other* shard. They look
like they don't exist. You get an answer, and it's wrong, and nothing
tells you.

There are three ways out:

- Cut both tables the same way, so that what belongs together is
  together.
- If one table is small, keep a whole copy on every machine.
- Write `GLOBAL JOIN`, which gathers the small table up once and sends
  it to every shard.

## Let somebody else do it

You may read all this and feel tired. That's reasonable.

**ClickHouse Cloud** is the same database, looked after by the company
that makes it. It works a little differently inside. All the data sits
in one big shared store, such as Amazon's S3, and the machines only
borrow it. There's nothing to cut up, because every machine can reach
everything. If you need more speed, you add machines, and send them
home when you're done.

Everything else in this book is true there too: parts, merges, sorting
keys, views. Only this chapter gets shorter.

## Summary

- Stay on one machine as long as you can.
- **Replicas** are copies. They keep you safe and share the reading.
- **ClickHouse Keeper** is the notice board the copies agree on.
- **Shards** are pieces. They make room. A `Distributed` table asks
  every piece and puts the answers together.
- Cut into even pieces, and keep related rows together.
- Be careful joining tables that are in pieces.

## Exercises

1. Your data fits easily on one machine, but the shop must never go
   down. Do you need replicas, shards, or both?
2. You write a row, look for it on another copy, and it isn't there.
   Is something broken?
3. Why would it be a mistake to shard the events by country?
4. Why are there usually three Keepers, and not two?
