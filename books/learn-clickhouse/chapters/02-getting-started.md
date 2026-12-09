# Getting Started

ClickHouse is a single binary. The same executable is the server, the
command-line client, and a serverless local engine. This chapter
installs it, runs your first queries, and builds the dataset used for
the rest of the book.

## Installing

The quickest route on macOS or Linux downloads one binary into the
current directory:

```{.bash .norun}
curl https://clickhouse.com/ | sh
./clickhouse --version
```

Other options:

- **macOS (Homebrew):** `brew install --cask clickhouse`
- **Debian/Ubuntu or RHEL:** official apt and yum repositories, which
  install `clickhouse-server` and `clickhouse-client` as services.
- **Docker** (illustrative):

```{.bash .norun}
docker run -d --name ch \
  -p 8123:8123 -p 9000:9000 \
  -e CLICKHOUSE_PASSWORD=changeme \
  clickhouse/clickhouse-server
docker exec -it ch clickhouse-client --password changeme
```

- **ClickHouse Cloud:** a managed service with a free trial. It adds
  separated storage and compute, but the SQL is the same.

## Three ways to run it

### clickhouse local

`clickhouse local` runs the full query engine without a server. It is
perfect for learning and for querying files on disk:

```{.bash .norun}
./clickhouse local
```

By default its tables vanish when you exit. Pass `--path` to keep
them:

```{.bash .norun}
./clickhouse local --path ./chdata
```

All examples in this book were run this way.

### clickhouse server and clickhouse client

For a long-running database, start the server and connect with the
client:

```{.bash .norun}
./clickhouse server          # terminal 1
./clickhouse client          # terminal 2
```

The server listens on two main ports:

- **9000** — the native TCP protocol used by `clickhouse client` and
  most drivers.
- **8123** — the HTTP interface. Anything that can make an HTTP
  request can query ClickHouse:

```{.bash .norun}
curl 'http://localhost:8123/' --data-binary 'SELECT version()'
```

### Running a query from the shell

Both `local` and `client` accept a query with `-q`, which makes
ClickHouse a handy command-line tool:

```{.bash .norun}
./clickhouse local -q "SELECT 2 + 2"
```

## First queries

ClickHouse speaks SQL. Some first steps:

```sql
SELECT version() >= '24' AS modern, 1 + 1 AS two;
```

`numbers(n)` is a *table function* that produces the integers `0` to
`n-1`. It is useful for generating test data:

```sql
SELECT
    number,
    number * number AS square
FROM numbers(5);
```

ClickHouse can pick an output format per query. `Vertical` prints one
column per line, which is handy for wide rows:

```sql
SELECT
    now() > '2020-01-01' AS after_2020,
    currentDatabase() AS db
FORMAT Vertical;
```

Other useful formats include `CSV`, `TSV`, `JSONEachRow`, `Parquet`,
`Markdown` and `PrettyCompact`.

## Databases and tables

A server holds databases, and databases hold tables. Create a
database for the book's examples:

```sql
CREATE DATABASE IF NOT EXISTS shop;
```

A table needs columns, an *engine* and, for the MergeTree family, an
`ORDER BY` clause. Here is the main table we will use, a stream of
web-analytics events:

```sql
CREATE TABLE shop.events
(
    event_time  DateTime('UTC'),
    user_id     UInt32,
    event_type  LowCardinality(String),
    country     LowCardinality(String),
    device      LowCardinality(String),
    url         String,
    duration_ms UInt32,
    revenue     Decimal(10, 2)
)
ENGINE = MergeTree
ORDER BY (event_type, event_time);
```

Don't worry about `LowCardinality`, `MergeTree` or `ORDER BY` yet.
Chapters 3 and 4 explain them.

## Loading the sample data

We will generate one million events spread over the first 90 days
of 2026. `cityHash64(number, k)` gives a deterministic pseudo-random
number for each row, so everyone gets the same data:

```sql
INSERT INTO shop.events
SELECT
    toDateTime('2026-01-01 00:00:00', 'UTC')
        + cityHash64(number, 1) % (90 * 86400) AS event_time,
    cityHash64(number, 2) % 50000 + 1 AS user_id,
    multiIf(cityHash64(number, 3) % 100 < 60, 'view',
            cityHash64(number, 3) % 100 < 85, 'click',
            cityHash64(number, 3) % 100 < 95, 'signup',
            'purchase') AS event_type,
    ['US', 'US', 'US', 'GB', 'DE', 'IN', 'BR', 'JP']
        [cityHash64(number, 4) % 8 + 1] AS country,
    ['desktop', 'mobile', 'mobile', 'tablet']
        [cityHash64(number, 5) % 4 + 1] AS device,
    concat('/page/',
           toString(cityHash64(number, 6) % 200)) AS url,
    cityHash64(number, 7) % 60000 AS duration_ms,
    if(event_type = 'purchase',
       (cityHash64(number, 8) % 20000) / 100, 0) AS revenue
FROM numbers(1000000);
```

Notice that the `revenue` expression refers to `event_type`, an alias
defined earlier in the same `SELECT`. ClickHouse allows aliases to be
reused anywhere in the query.

A second table holds the users:

```sql
CREATE TABLE shop.users
(
    user_id     UInt32,
    signup_date Date,
    plan        LowCardinality(String),
    age         UInt8,
    email       String
)
ENGINE = MergeTree
ORDER BY user_id;

INSERT INTO shop.users
SELECT
    number + 1 AS user_id,
    toDate('2025-01-01')
        + cityHash64(number, 10) % 365 AS signup_date,
    ['free', 'free', 'free', 'pro', 'team']
        [cityHash64(number, 11) % 5 + 1] AS plan,
    18 + cityHash64(number, 12) % 50 AS age,
    concat('user', toString(number + 1),
           '@example.com') AS email
FROM numbers(50000);
```

Check that it worked:

```sql
SELECT event_type, count() AS events
FROM shop.events
GROUP BY event_type
ORDER BY events DESC;
```

`GROUP BY ALL` groups by every non-aggregate column in the `SELECT`,
saving some typing:

```sql
SELECT country, device, count() AS events
FROM shop.events
WHERE country IN ('GB', 'JP')
GROUP BY ALL
ORDER BY country, device;
```

## Exploring with DESCRIBE and system tables

`DESCRIBE` lists a table's columns:

```sql
DESCRIBE TABLE shop.users
SETTINGS describe_compact_output = 1;
```

ClickHouse exposes its own state as tables in the `system` database.
You will use them constantly. A few to know now:

- `system.tables` and `system.columns` — schema information.
- `system.parts` — the data files behind each table.
- `system.query_log` — every query the server ran (server only).
- `system.settings` — the current value of every setting.
- `system.functions` — every function, with documentation.

How much space does our data use?

```sql
SELECT
    table,
    sum(rows) AS rows,
    formatReadableSize(sum(data_compressed_bytes)) AS on_disk,
    formatReadableSize(sum(data_uncompressed_bytes)) AS raw
FROM system.parts
WHERE database = 'shop' AND active
GROUP BY table;
```

One million rows of events fit in a few megabytes.

## Querying files directly

`clickhouse local` can query files without loading them first. Write
some data to a file:

```sql
INSERT INTO FUNCTION
    file('/tmp/chbook-sample.csv', 'CSVWithNames')
SELECT * FROM shop.users LIMIT 1000
SETTINGS engine_file_truncate_on_insert = 1;
```

Then query it like a table. ClickHouse infers the schema from the
file:

```sql
SELECT plan, count() AS users, round(avg(age), 1) AS avg_age
FROM file('/tmp/chbook-sample.csv')
GROUP BY plan
ORDER BY plan;
```

The same works for Parquet, JSON, and many other formats, and for
remote files with `url()` and `s3()` (chapter 9). From the shell,
this makes ClickHouse a fast replacement for ad-hoc scripts:

```{.bash .norun}
clickhouse local -q "
  SELECT status, count() FROM 'access_log.json'
  GROUP BY status"
```

## Summary

- One binary provides `server`, `client` and `local`.
- `clickhouse local` runs queries without a server and can query
  files in place.
- The native protocol uses port 9000; HTTP uses port 8123.
- `system.*` tables describe everything about the running database.
- The `shop.events` and `shop.users` tables are the running examples
  for this book.

## Exercises

1. Using `numbers()`, return the even numbers between 0 and 20.
2. How many distinct users appear in `shop.events`?
3. Which country produced the most `purchase` events?
4. Use `system.columns` to list the columns of `shop.events` with
   their compressed size on disk.
