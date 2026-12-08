# Scaling and Operations

Everything so far ran on one machine, and one machine goes a long way:
a single modern server can hold tens of terabytes and scan billions of
rows per second. Eventually you need more — for availability, for
capacity, or for concurrency. This chapter covers replication,
sharding, ClickHouse Cloud, and the day-to-day work of running
ClickHouse: access control, backups and monitoring.

The examples here need a cluster and are illustrative.

## Scale up first

Before distributing, make sure you need to. A single node is simpler
to run, has no network hops in queries, and avoids distributed-query
pitfalls. Many companies run very large workloads on a handful of big
servers. Add replicas for availability early; add shards only when one
server can no longer hold or scan the data fast enough.

## Replication

**Replication** keeps identical copies of a table on several servers.
If one fails, the others keep serving reads and writes.

Replication is per table. Use the `Replicated` version of any
MergeTree engine:

```{.sql .norun}
CREATE TABLE events ON CLUSTER my_cluster
(
    event_time DateTime('UTC'),
    user_id    UInt32,
    event_type LowCardinality(String)
)
ENGINE = ReplicatedMergeTree(
    '/clickhouse/tables/{shard}/events',
    '{replica}')
ORDER BY (event_type, event_time);
```

- The first argument is a path in **ClickHouse Keeper**, shared by
  all replicas of this table on one shard.
- The second names this replica. `{shard}` and `{replica}` are
  *macros* defined in each server's configuration.
- `ON CLUSTER` runs the DDL on every server in the cluster.

How it works:

- **Every replica accepts writes.** There is no leader for inserts.
- A replica that receives an insert writes the part locally and
  records it in Keeper. The others fetch the part from it.
- Merges are coordinated through Keeper so replicas end up with the
  same parts.
- Replication is **asynchronous**: a freshly inserted row may take a
  moment to appear on other replicas. `insert_quorum` can require
  several replicas to confirm a write.

### ClickHouse Keeper

Keeper is a coordination service compatible with Apache ZooKeeper,
written in C++ and built into the ClickHouse binary. It stores
replication metadata and runs as a cluster of three (or five) nodes
using the Raft consensus algorithm. Run it on separate machines, or at
least separate disks, from your data nodes in production.

### Replicated databases

The `Replicated` *database* engine goes one step further: all DDL in
the database is replicated automatically, so you no longer need
`ON CLUSTER` on each statement.

```{.sql .norun}
CREATE DATABASE shop
ENGINE = Replicated('/clickhouse/databases/shop',
                    '{shard}', '{replica}');
```

## Sharding

**Sharding** splits a table's rows across several servers, so each
holds and scans only part of the data. The pattern is two tables:

1. A **local table** on each shard, holding that shard's rows. It is
   usually replicated too.
2. A **`Distributed` table** that holds no data and routes queries
   and inserts to the local tables.

```{.sql .norun}
CREATE TABLE events_all ON CLUSTER my_cluster
AS events
ENGINE = Distributed(my_cluster, default, events,
                     cityHash64(user_id));
```

The arguments are the cluster name, database, local table, and a
**sharding key**: rows with the same key go to the same shard.

When you query `events_all`:

1. The server you connected to — the *initiator* — sends the query to
   one replica of every shard.
2. Each shard computes a partial result on its own data — for
   aggregations, partial aggregate states.
3. The initiator merges the partial results and returns them.

Aggregations parallelise beautifully this way. Joins need more care:
by default each shard joins its local rows only. `GLOBAL JOIN` and
`GLOBAL IN` send the right-hand side to every shard. Sharding both
tables by the join key avoids the problem entirely.

### Choosing a sharding key

- **Even distribution.** A hash of a high-cardinality column such as
  `user_id` or `rand()`.
- **Co-location.** If queries usually look at one tenant or one user,
  shard by that, so each query touches one shard and joins stay local.
- **Stability.** Resharding later means moving data; choose carefully.

### Defining the cluster

Clusters are described in the server configuration:

```{.xml .norun}
<remote_servers>
  <my_cluster>
    <shard>
      <replica><host>ch-1a</host><port>9000</port></replica>
      <replica><host>ch-1b</host><port>9000</port></replica>
    </shard>
    <shard>
      <replica><host>ch-2a</host><port>9000</port></replica>
      <replica><host>ch-2b</host><port>9000</port></replica>
    </shard>
  </my_cluster>
</remote_servers>
```

That is two shards with two replicas each: four servers.

### Parallel replicas

An alternative to sharding is **parallel replicas**: every replica
holds all the data, and a single query is split across replicas by
granule ranges. You scale query speed without choosing a sharding
key. It is enabled with `enable_parallel_replicas` and is the main
way ClickHouse Cloud scales single queries.

## ClickHouse Cloud

ClickHouse Cloud is the managed service from ClickHouse, Inc. The SQL
is the same, but the architecture differs:

- **Storage and compute are separate.** Data lives in object storage
  (S3, GCS, Azure); servers cache what they need.
- **`SharedMergeTree`** replaces `ReplicatedMergeTree`. Any
  `MergeTree` table you create becomes shared automatically, and every
  server can read all the data.
- **No sharding to manage.** Scale by adding replicas or making them
  larger, and use parallel replicas for big queries.
- **Compute–compute separation**: several groups of servers can share
  the same data, for example one for ingestion and one for
  dashboards.

The concepts in this book — parts, sorting keys, merges, views —
apply unchanged.

## Access control

ClickHouse has SQL-based users, roles and grants:

```{.sql .norun}
CREATE ROLE analyst;
GRANT SELECT ON shop.* TO analyst;

CREATE USER ana IDENTIFIED BY 'a-long-password'
    DEFAULT ROLE analyst;

-- Only see rows for one tenant
CREATE ROW POLICY tenant_7 ON shop.events
    FOR SELECT USING tenant_id = 7 TO ana;
```

Protect the cluster from runaway queries with **settings profiles**
and **quotas**:

```{.sql .norun}
CREATE SETTINGS PROFILE analysts SETTINGS
    max_memory_usage = 10000000000,
    max_execution_time = 60
TO analyst;

CREATE QUOTA analysts_hourly
    FOR INTERVAL 1 HOUR MAX queries = 1000
TO analyst;
```

Two habits: give the `default` user a password (or disable it), and
give applications their own users with only the grants they need.

## Backups

`BACKUP` and `RESTORE` copy tables or whole databases to a disk or to
object storage. Backups can be incremental:

```{.sql .norun}
BACKUP DATABASE shop
TO S3('https://my-bucket.s3.amazonaws.com/backups/shop-1',
      'KEY_ID', 'SECRET');

BACKUP DATABASE shop
TO S3('https://my-bucket.s3.amazonaws.com/backups/shop-2',
      'KEY_ID', 'SECRET')
SETTINGS base_backup = S3(
    'https://my-bucket.s3.amazonaws.com/backups/shop-1',
    'KEY_ID', 'SECRET');

RESTORE TABLE shop.events AS shop.events_restored
FROM S3('https://my-bucket.s3.amazonaws.com/backups/shop-2',
        'KEY_ID', 'SECRET');
```

Replication is **not** a backup: a `DROP TABLE` or a bad `DELETE`
replicates too. Test restores regularly.

## Monitoring

ClickHouse monitors itself through system tables:

| Table | Shows |
|---|---|
| `system.metrics` | current values: running queries, connections |
| `system.events` | counters since start: queries, rows inserted |
| `system.asynchronous_metrics` | memory, CPU, disk, and more |
| `system.query_log` | every query, with resources used |
| `system.part_log` | part creation, merges and removals |
| `system.merges` | merges in progress |
| `system.mutations` | mutations and their progress |
| `system.replicas` | replication health and lag |
| `system.errors` | error counts by type |

The server also exposes a built-in dashboard at `/dashboard` on the
HTTP port and can serve Prometheus metrics.

Things worth alerting on:

- **Parts per partition** approaching `parts_to_delay_insert`.
- **Replication lag** (`absolute_delay` in `system.replicas`).
- **Stuck mutations** (`is_done = 0` for a long time).
- **Failed queries** by error type.
- **Disk space**, especially during big merges, which need free space
  for the new part.

```{.sql .norun}
-- Partitions with the most active parts
SELECT database, table, partition, count() AS parts
FROM system.parts
WHERE active
GROUP BY database, table, partition
ORDER BY parts DESC
LIMIT 10;
```

## Configuration and upgrades

The server reads `config.xml` and `users.xml`, plus override files in
`config.d/` and `users.d/`. Put your changes in override files so
upgrades don't overwrite them. Most settings can also be changed with
SQL.

ClickHouse releases monthly. Two releases a year are **LTS**
(long-term support) releases, supported for a year. Production
systems often run LTS and upgrade one replica at a time.

## Summary

- Scale up first; add replicas for availability, shards for capacity.
- `ReplicatedMergeTree` plus ClickHouse Keeper gives multi-writer,
  asynchronous replication.
- `Distributed` tables fan queries out to shards and merge partial
  results.
- ClickHouse Cloud separates storage from compute and removes manual
  sharding.
- Use roles, profiles and quotas for access control; `BACKUP` for
  backups; system tables for monitoring.

## Exercises

1. You have 2 TB of data and need to survive the loss of any one
   server. What is the minimum cluster layout?
2. A dashboard query on a `Distributed` table joins events with a
   small `users` table and returns wrong counts. What is likely wrong,
   and what are two fixes?
3. Why isn't replication a substitute for backups?
4. Write the SQL to create a read-only user for the `shop` database
   that cannot run queries longer than 30 seconds.
