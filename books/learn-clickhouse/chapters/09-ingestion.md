# Getting Data In

ClickHouse can ingest millions of rows per second, but only if you
feed it the way it likes. This chapter covers how inserts work, the
formats and sources ClickHouse reads, and the patterns for batch and
streaming ingestion.

## Why batch size matters

Recall from chapter 4 that every insert creates at least one part on
disk, and background merges combine parts. That design has a
consequence:

- **One insert of 100,000 rows** creates one part. Cheap.
- **100,000 inserts of one row** create 100,000 parts. Merges cannot
  keep up, queries open thousands of files, and eventually inserts
  fail.

ClickHouse protects itself with table settings:

```sql
SELECT name, value
FROM system.merge_tree_settings
WHERE name IN ('parts_to_delay_insert',
    'parts_to_throw_insert');
```

Once a partition has more than `parts_to_delay_insert` active parts,
inserts are slowed down. Beyond `parts_to_throw_insert`, they fail
with the famous **`Too many parts`** error.

The rules of thumb:

1. **Insert in batches** of at least 1,000 rows, ideally 10,000 to
   1,000,000.
2. **Insert about once per second** per table, or less often.
3. **Don't over-partition** (chapter 4): one insert touching 50
   partitions creates 50 parts.

## Asynchronous inserts

Batching is easy for a pipeline, but hard for many small clients such
as IoT devices or serverless functions. **Asynchronous inserts** move
batching into the server: it collects small inserts in memory and
flushes them as one part when the buffer is large enough or old
enough.

```sql
SELECT name, value
FROM system.settings
WHERE name IN ('async_insert', 'wait_for_async_insert',
               'async_insert_busy_timeout_max_ms');
```

In ClickHouse 26.11 asynchronous inserts are on by default. In older
versions, turn them on per query or per user:

```{.sql .norun}
INSERT INTO logs
SETTINGS async_insert = 1, wait_for_async_insert = 1
VALUES (now(), 'info', 'hello');
```

With `wait_for_async_insert = 1`, the client gets its
acknowledgement only after the data is safely written. Setting it to
0 returns immediately — faster, but you can lose data if the server
crashes before the flush. Keep it at 1 unless you can tolerate loss.

## Formats

ClickHouse reads and writes more than 70 formats. The ones you will
meet most:

| Format | Notes |
|---|---|
| `CSV`, `CSVWithNames` | ubiquitous; slower to parse |
| `TSV`, `TabSeparatedWithNames` | simple and fast |
| `JSONEachRow` | one JSON object per line (NDJSON) |
| `Parquet` | columnar; the best choice for files |
| `Native` | ClickHouse's own; fastest between servers |
| `RowBinary` | compact binary rows, used by drivers |
| `Values` | `(1, 'a'), (2, 'b')` as in SQL |

Any of them can follow `INSERT ... FORMAT`. Here is NDJSON, the
common choice for applications:

```sql
CREATE TABLE shop.app_logs
(
    ts    DateTime('UTC'),
    level LowCardinality(String),
    msg   String
)
ENGINE = MergeTree
ORDER BY ts;
```

```sql
INSERT INTO shop.app_logs FORMAT JSONEachRow
{"ts": "2026-04-01 10:00:00", "level": "info", "msg": "started"}
{"ts": "2026-04-01 10:00:05", "level": "error", "msg": "disk full"}
```

```sql
SELECT * FROM shop.app_logs;
```

The data after `FORMAT` must be the last thing in the query.

## Loading files

### From the shell

The client reads data from standard input:

```{.bash .norun}
clickhouse client \
  --query "INSERT INTO shop.app_logs FORMAT JSONEachRow" \
  < logs.ndjson

# Or from inside the client:
INSERT INTO shop.app_logs FROM INFILE 'logs.ndjson.gz'
FORMAT JSONEachRow;
```

`FROM INFILE` decompresses `.gz`, `.zst` and other formats by
extension.

### With table functions

Table functions read files as if they were tables, so loading is just
`INSERT ... SELECT`. Let's write a Parquet file and inspect it:

```sql
INSERT INTO FUNCTION file('/tmp/chbook-jp.parquet', 'Parquet')
SELECT * FROM shop.events
WHERE country = 'JP'
SETTINGS engine_file_truncate_on_insert = 1;
```

ClickHouse infers a file's schema from its contents:

```sql
DESCRIBE file('/tmp/chbook-jp.parquet')
SETTINGS describe_compact_output = 1;
```

Notice what changed on the round trip. Parquet has no
`LowCardinality`, so those columns came back as `String`, and
`DateTime` became `DateTime64(3)`. **Always define your table's types
explicitly** rather than trusting inference. A handy shortcut copies
the columns of an existing table, with no rows:

```sql
CREATE TABLE shop.events_jp
ENGINE = MergeTree
ORDER BY (event_type, event_time)
AS SELECT * FROM shop.events WHERE 0;

INSERT INTO shop.events_jp
SELECT * FROM file('/tmp/chbook-jp.parquet');

SELECT count() AS rows FROM shop.events_jp;
```

Values are converted to the target types on insert.

### Remote files and object storage

The same works for HTTP and object storage, with glob patterns to read
many files at once:

```{.sql .norun}
-- Illustrative: every Parquet file for 2026 in a bucket
INSERT INTO events
SELECT *
FROM s3(
    'https://my-bucket.s3.amazonaws.com/events/2026-*.parquet',
    'AWS_KEY_ID', 'AWS_SECRET', 'Parquet');

-- Illustrative: a CSV over HTTP
SELECT count() FROM url('https://example.com/data.csv',
                        'CSVWithNames');
```

On a cluster, `s3Cluster(...)` spreads the files across all servers.
ClickHouse Cloud and recent versions also support *named collections*
so credentials don't appear in queries.

### Inline data

`format()` parses a string as data, which is handy for tests:

```sql
SELECT *
FROM format(CSVWithNames, 'id,name
1,ana
2,ben');
```

## Exporting data

Exporting is the mirror image:

```{.sql .norun}
-- To a local file (from the client)
SELECT * FROM shop.events
INTO OUTFILE 'events.parquet' FORMAT Parquet;

-- To object storage (illustrative)
INSERT INTO FUNCTION s3(
    'https://my-bucket.s3.amazonaws.com/export/events.parquet',
    'Parquet')
SELECT * FROM shop.events;
```

## Streaming ingestion

### Kafka

The `Kafka` table engine consumes a topic. On its own it is just a
cursor; pair it with a materialized view (chapter 8) that moves rows
into a MergeTree table:

```{.sql .norun}
-- Illustrative
CREATE TABLE events_queue
(
    event_time DateTime,
    user_id    UInt32,
    event_type String
)
ENGINE = Kafka
SETTINGS kafka_broker_list = 'kafka:9092',
         kafka_topic_list = 'events',
         kafka_group_name = 'clickhouse',
         kafka_format = 'JSONEachRow';

CREATE MATERIALIZED VIEW events_from_kafka TO events AS
SELECT * FROM events_queue;
```

The view reads batches from Kafka and inserts them, so batch sizes
stay healthy even with many small messages. Similar engines exist for
RabbitMQ and NATS.

### Change data capture

To mirror an OLTP database into ClickHouse, stream its changes (CDC)
and land them in a `ReplacingMergeTree` keyed on the primary key with
a version column (chapter 7). Tools include Debezium with Kafka,
PeerDB, and ClickPipes in ClickHouse Cloud.

## Retries and duplicates

Networks fail. If an insert times out, did it succeed? Retrying could
duplicate the data. ClickHouse helps:

- **Replicated tables** remember a hash of recent inserted blocks
  (`insert_deduplicate = 1`). Retrying the *identical* insert is
  ignored.
- **Non-replicated tables** do the same if you set the
  `non_replicated_deduplication_window` table setting.
- An explicit `insert_deduplication_token` setting lets you control
  the identity of each batch.

For this to work, a retry must send exactly the same rows in the same
order.

```sql
DROP TABLE shop.app_logs;
DROP TABLE shop.events_jp;
```

## Summary

- Each insert creates parts. Insert in large batches, about once per
  second per table.
- Asynchronous inserts batch many small inserts on the server. Keep
  `wait_for_async_insert = 1` for safety.
- Table functions such as `file`, `url` and `s3` make loading an
  `INSERT ... SELECT`.
- Define types explicitly instead of relying on inference.
- Use Kafka plus a materialized view, or CDC into
  `ReplacingMergeTree`, for streaming.

## Exercises

1. Export the `users` table to an NDJSON file, then load it into a
   new table `users_copy` and check the row count.
2. A service makes 2,000 single-row inserts per second. What two
   options do you have, and which is simpler?
3. Why does `DESCRIBE` on a Parquet file show `String` where your
   original table had `LowCardinality(String)`?
4. What must be true of a retried insert for deduplication to work?
