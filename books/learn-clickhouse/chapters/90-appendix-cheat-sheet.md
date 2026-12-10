# Appendix A: Cheat Sheet {.unnumbered}

For the morning, when you are back at a computer.

## Running ClickHouse {.unnumbered}

```{.bash .norun}
clickhouse local                     # engine, no server
clickhouse local --path ./data       # keep tables
clickhouse server                    # start a server
clickhouse client                    # connect (port 9000)
clickhouse client -q "SELECT 1"      # one query
curl localhost:8123 --data-binary 'SELECT 1'   # HTTP
```

## A typical table {.unnumbered}

```{.sql .norun}
CREATE TABLE events (
    time     DateTime('UTC') CODEC(Delta, ZSTD),
    kind     LowCardinality(String),
    user_id  UInt32,
    price    Decimal(10, 2)
) ENGINE = MergeTree
ORDER BY (kind, time);
```

Optional lines: `PARTITION BY toYYYYMM(time)` before `ORDER BY`, and
`TTL time + INTERVAL 1 YEAR` after it.

## Choosing an engine {.unnumbered}

| Need | Engine |
|---|---|
| Append-only facts | `MergeTree` |
| Latest version per key | `ReplacingMergeTree(ver)` |
| Latest non-NULL per column | `CoalescingMergeTree` |
| Running sums | `SummingMergeTree` |
| Any pre-aggregation | `AggregatingMergeTree` |
| Discard rows, keep views firing | `Null` |
| High availability | `Replicated*MergeTree` |
| Fan out across shards | `Distributed` |

## Query patterns {.unnumbered}

| Task | ClickHouse way |
|---|---|
| Distinct count | `uniq(x)`; exact: `uniqExact(x)` |
| Percentile | `quantile(0.95)(x)` |
| Value at max | `argMax(value, ts)` |
| Filtered aggregate | `sumIf(x, cond)` |
| Top N per group | `LIMIT n BY group` |
| Fill time gaps | `ORDER BY t WITH FILL` |
| Funnel | `windowFunnel(window)(ts, c1, c2)` |
| Rows to array | `groupArray(x)` |
| Array to rows | `arrayJoin(arr)` |
| Lookup table | `dictGet('dict', 'attr', key)` |
| Value at a time | `ASOF JOIN` |
| Typed parameter | `{name:Type}` |

## Inspecting {.unnumbered}

| Question | Query |
|---|---|
| Which granules are read? | `EXPLAIN indexes = 1 SELECT ...` |
| How big is each column? | `system.columns` |
| How many parts? | `system.parts WHERE active` |
| Slow queries? | `system.query_log` |
| Running merges? | `system.merges` |
| Mutation progress? | `system.mutations` |
| Replication lag? | `system.replicas` |
| What does a setting do? | `system.settings` |
| Which functions exist? | `system.functions` |

## Changing data {.unnumbered}

| Need | Statement |
|---|---|
| Delete some rows | `DELETE FROM t WHERE ...` |
| Fix some values | `UPDATE t SET ... WHERE ...` |
| Bulk rewrite | `ALTER TABLE t UPDATE ... WHERE ...` |
| Drop a month | `ALTER TABLE t DROP PARTITION 202601` |
| Expire by age | `TTL ts + INTERVAL 90 DAY` |
| Force a merge (rarely) | `OPTIMIZE TABLE t FINAL` |

## Ten rules {.unnumbered}

1. Choose `ORDER BY` from your most common filters, low cardinality
   first.
2. Use the smallest types; `LowCardinality` for repeated strings.
3. Avoid `Nullable` unless `NULL` means something.
4. Insert in big batches, or use async inserts.
5. Partition by month at most, or not at all.
6. Never `SELECT *` in production queries.
7. Use approximate functions unless you need exact answers.
8. Precompute with materialized views and projections.
9. Prefer inserts (`ReplacingMergeTree`) over updates.
10. Check `EXPLAIN indexes = 1` before and after every change.
