# Appendix B: Answers {.unnumbered}

## Chapter 1 {.unnumbered}

1. About 1.5%: three columns out of two hundred. A database that
   stores rows would read it all.
2. A column holds one kind of thing, with the same few values
   repeated. A receipt mixes names, dates and prices, which have
   nothing in common.
3. No. Finding one guest, and moving one guest, are jobs for a
   transactional database. ClickHouse would suit a question such as
   "how full were we, each night, for the last ten years?"

## Chapter 2 {.unnumbered}

1. Three: `page`, `revenue` and `event_type`.
2. Keep the rows where `page` is `/tea` and `event_type` is
   `purchase`. Make a pile for each country, and count each pile.
3. Counting and adding up can tell different stories. It's worth
   asking more than one question before deciding anything.

## Chapter 3 {.unnumbered}

1. `UInt8` would do for pillows, unless you sell to hotels. The world
   has about eight billion people, too many for a `UInt32`, so use a
   `UInt64`.
2. Days of the week, yes: there are only seven. Phone numbers, no:
   nearly all of them are different.
3. Yes. "Didn't say" is very different from "didn't sleep".
4. The column has no time zone, so each server showed its own local
   time.

## Chapter 4 {.unnumbered}

1. You only ever compare the two top cards. Adding to one big deck
   means finding the right place for every card.
2. ClickHouse merged them in the background.
3. The table has no partitions, the part holds batches 4 to 9, and
   it has been through two rounds of merging.
4. Each customer gets a separate drawer. A million customers means at
   least a million parts, and parts in different drawers never merge.

## Chapter 5 {.unnumbered}

1. It keeps one note for every 8,192 rows, instead of one for each
   row.
2. One city for all time. Those rows are side by side. One hour in
   all cities is scattered, with a little in each city's section.
3. `(program, time)`. Program has few values and is always asked
   about. Time comes last.
4. It makes long runs of equal values. That lets the next column help
   too, and it compresses well.

## Chapter 6 {.unnumbered}

1. The median, which is $30,000. The average is $127,000, and nobody
   in the café earns anything like that.
2. Otherwise one person visiting twice would be counted as two.
3. About 800. One ticket in ten ends in 0, so ten times as many.
4. `argMin(page, event_time)`, grouped by customer. It is the mirror
   image of `argMax`.

## Chapter 7 {.unnumbered}

1. `[6, 9]`.
2. Fewer. They have less time to finish.
3. The quiet days had no rows, so the chart skipped over them. `WITH
   FILL` would show them as zeros.
4. A window function, which lets each row look at the one before.

## Chapter 8 {.unnumbered}

1. The countries. It's the small one.
2. Those customers had no match in a `LEFT JOIN`, so their ages were
   filled in with 0.
3. An `ASOF` join. It finds the last rate set before each order.
4. Warehouses, yes: a small table that rarely changes. Visits, no:
   too big for memory.

## Chapter 9 {.unnumbered}

1. Have the program save up its rows and send them once a second. Or
   use asynchronous inserts, and let the server do it.
2. It's faster. That's reasonable if losing a few rows doesn't matter,
   as with a thermometer that reports every second.
3. Both store columns, not rows. ClickHouse can read only the ones it
   needs.
4. If the first try did arrive, the batch no longer matches its
   fingerprint, so everything in it is saved twice.

## Chapter 10 {.unnumbered}

1. The two rows are in different parts that haven't been merged yet.
2. To put it back. The parts happened to be merged when they looked.
   The next change will make a new part, and both prices will show.
3. Some rows with the same key may not have been merged, so each key
   can still have several rows.
4. A `ReplacingMergeTree` sorted by customer, with the date of the
   change. Add a row whenever somebody moves, and read with `FINAL`.

## Chapter 11 {.unnumbered}

1. Nothing. The clerk only sees rows that arrive after sitting down.
2. The smallest is 300, if everyone on Sunday had also come on
   Saturday. The largest is 500, if nobody came twice.
3. A refreshable one. To know who is in the top ten, it must look at
   every customer, and not just the newest batch.
4. Each is another copy of the table. They use up disk, and make every
   insert slower.

## Chapter 12 {.unnumbered}

1. Drop the twelve oldest partitions.
2. The rows have only been crossed out. They will go when their parts
   are next merged.
3. A TTL of 90 days.
4. Add a new row each time the status changes, with the order's number
   and the time. The newest row is the current status, and you keep
   the history too.

## Chapter 13 {.unnumbered}

1. The sorting key. The question probably filters by a column that
   isn't near the front.
2. No. It can only say "definitely not" or "maybe".
3. No. Every granule holds all three devices, so nothing could ever
   be skipped.
4. Lottery numbers, no: the gaps are as big as the numbers. A rising
   counter, yes: the gaps are small.

## Chapter 14 {.unnumbered}

1. Replicas. Shards are for data that doesn't fit.
2. Probably not. Copies take a moment to catch up.
3. The pieces would be uneven. One shard would hold the whole United
   States, and do most of the work.
4. Two of them must agree before a note goes up. With three, one can
   fail and two are left. With two, losing either one stops
   everything.

## Chapter 15 {.unnumbered}

1. Probably nothing. All three replicas copied the deletion. A backup
   would have saved you.
2. You can give it only the permissions it needs, set its own limits,
   and see in the log which questions are its.
3. Merges write a new part before removing the old ones, and they
   happen whether or not new data arrives.
4. Only you know.

## Chapter 16 {.unnumbered}

1. Promote it to a proper column.
2. It compares letters, not meanings.
3. Perhaps a little soft, quite bright, and very loud: about 0.2, 0.6,
   0.9. Its nearest neighbour would be the clock.
4. There's no wrong answer. But "read less" is a good one.
