# Appendix C: Common Errors {.unnumbered}

Every ClickHouse error has a number and a name, such as
`Code: 252 ... (TOO_MANY_PARTS)`. The name is the useful part to
search for. Here are the ones you are most likely to meet.

## TOO_MANY_PARTS {.unnumbered}

> Too many parts (3001) in table ... Merges are processing
> significantly slower than inserts.

**Cause:** too many small inserts, or a partition key that spreads
each insert over many partitions.

**Fix:** batch inserts or enable asynchronous inserts; partition more
coarsely. See chapter 9.

## MEMORY_LIMIT_EXCEEDED {.unnumbered}

> Memory limit (for query) exceeded: would use 10.00 GiB ...

**Cause:** a large `GROUP BY`, `ORDER BY`, `JOIN` or `uniqExact`.

**Fix:** filter more, use approximate functions, put the smaller table
on the build side of a join, or allow spilling to disk
(`max_bytes_ratio_before_external_group_by`, `grace_hash` joins).

## UNKNOWN_IDENTIFIER {.unnumbered}

A column or alias name is wrong or not in scope:

```{.sql .error}
SELECT event_typ FROM shop.events LIMIT 1;
```

ClickHouse suggests close matches; read the whole message.

## CANNOT_PARSE_TEXT and friends {.unnumbered}

A value doesn't match the column type:

```{.sql .error}
SELECT toUInt8('abc');
```

**Fix:** use `toUInt8OrNull` / `toUInt8OrZero` when converting, and
when loading files consider `input_format_allow_errors_num` or
`input_format_allow_errors_ratio` to skip bad rows.

## NO_COMMON_TYPE and ILLEGAL_TYPE_OF_ARGUMENT {.unnumbered}

ClickHouse won't silently mix incompatible types. An array, for
example, needs a single element type:

```{.sql .error}
SELECT [1, 'a'];
```

**Fix:** convert explicitly, for example `[toString(1), 'a']`.

## TIMEOUT_EXCEEDED {.unnumbered}

A query ran longer than `max_execution_time`. Raise the limit only
after checking `EXPLAIN indexes = 1` for a schema problem.

## TABLE_IS_READ_ONLY {.unnumbered}

A replicated table cannot reach ClickHouse Keeper, so it refuses
writes. Check Keeper's health and the server's connection to it.

## TOO_MANY_SIMULTANEOUS_QUERIES {.unnumbered}

The server's `max_concurrent_queries` limit was reached. Add replicas,
cache dashboard queries, or reduce polling frequency.

## Wrong results, no error {.unnumbered}

Not an error message, but the most common surprise:

- **Duplicates in `ReplacingMergeTree`** — merges haven't happened.
  Use `FINAL` or `argMax` (chapter 10).
- **Wrong sums from `SummingMergeTree` or a view** — re-aggregate when
  reading (chapters 10 and 11).
- **Zeros instead of `NULL` after a `LEFT JOIN`** — set
  `join_use_nulls = 1` (chapter 8).
- **Times off by hours** — set time zones explicitly on `DateTime`
  columns (chapter 3).
- **`rand()` or `generateUUIDv4()` repeated in one row** — identical
  expressions are computed once, so pass each a different dummy
  argument: `rand(1)`, `rand(2)`.
