# JSON, Search and the Ecosystem

ClickHouse started as a database for neatly typed event tables. Recent
versions handle messier data and new workloads: semi-structured JSON,
full-text search over logs, and vector search for AI applications.
This chapter covers those features and the tools around ClickHouse.

## The JSON type

Logs, traces and API payloads rarely have a fixed schema. The `JSON`
type stores such documents while keeping ClickHouse's speed: each path
in the documents becomes its own column under the hood, with its own
type.

```sql
CREATE TABLE shop.logs
(
    ts   DateTime64(3, 'UTC'),
    data JSON(service LowCardinality(String))
)
ENGINE = MergeTree
ORDER BY ts;
```

The `service` *type hint* fixes that path's type. Other paths get
their types from the data.

```sql
INSERT INTO shop.logs FORMAT JSONEachRow
{"ts": "2026-04-01 10:00:00.000", "data": {"service": "api", "status": 200, "user": {"id": 7, "plan": "pro"}}}
{"ts": "2026-04-01 10:00:01.250", "data": {"service": "api", "status": 500, "error": "timeout"}}
{"ts": "2026-04-01 10:00:02.000", "data": {"service": "web", "status": "ok", "user": {"id": 9}}}
```

Paths are read with dot notation, and missing paths are `NULL`:

```sql
SELECT
    data.service AS service,
    data.status AS status,
    dynamicType(data.status) AS status_type,
    data.user.id AS user_id
FROM shop.logs;
```

Notice that `status` holds an integer in two rows and a string in the
third. Each path has the `Dynamic` type, which records the actual type
per row. To insist on one type, use the `.:Type` syntax; rows of other
types become `NULL`:

```sql
SELECT data.status.:Int64 AS numeric_status
FROM shop.logs;
```

Discover the paths and types in your data:

```sql
SELECT JSONAllPathsWithTypes(data) AS paths
FROM shop.logs
LIMIT 1;
```

Reading `data.user.id` reads only that path's column, not the whole
document. That is the big difference from storing JSON as a `String`
and parsing it with `JSONExtract*` functions at query time — which
still works, and is fine for rarely queried data.

### Practical advice

- Add **type hints** for paths you know and query often.
- Promote the most important fields to **real columns** so they can be
  in the sorting key.
- `max_dynamic_paths` limits how many paths get their own column; the
  rest share a compact fallback storage. Very wide, unpredictable
  documents should set it deliberately.
- Use `SKIP path` or `SKIP REGEXP` in the type definition to drop
  paths you never need.

```sql
DROP TABLE shop.logs;
```

### Variant and Dynamic

The building blocks of `JSON` are available on their own:

- `Variant(T1, T2, ...)` stores one of a fixed list of types per row.
- `Dynamic` stores a value of any type.

```sql
SELECT
    arrayJoin([1::Variant(UInt64, String),
               'one'::Variant(UInt64, String)]) AS v,
    variantType(v) AS type;
```

## Full-text search

Log search — "find all lines containing `timeout`" — is a common need.
Without an index, `LIKE '%timeout%'` scans every row. That is fast in
ClickHouse, but it still reads everything.

The **text index** is an inverted index: for each token, it records
which granules contain it.

```sql
CREATE TABLE shop.messages
(
    id  UInt32,
    msg String,
    INDEX msg_idx msg TYPE text(tokenizer = 'splitByNonAlpha')
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO shop.messages
SELECT
    number,
    concat(
        ['user', 'order', 'cart', 'payment']
            [number % 4 + 1], ' ',
        ['created', 'updated', 'viewed'][number % 3 + 1],
        if(number % 50000 = 7, ' disk full error', ' ok'))
FROM numbers(500000);
```

Search with token functions:

```sql
SELECT id, msg
FROM shop.messages
WHERE hasToken(msg, 'error')
ORDER BY id
LIMIT 3;
```

```sql
SELECT count() AS matches
FROM shop.messages
WHERE hasAllTokens(msg, ['payment', 'viewed']);
```

`hasAnyTokens` matches any of a list. The index skips granules that
don't contain the token:

```sql
EXPLAIN indexes = 1
SELECT id FROM shop.messages
WHERE hasToken(msg, 'error');
```

Only 10 of 62 granules are read. The text index is newer than the
rest of this book's features; check the documentation for the
tokenizers and functions your version supports. Older alternatives
are the `tokenbf_v1` and `ngrambf_v1` bloom filter indexes from
chapter 11.

```sql
DROP TABLE shop.messages;
```

## Vector search

AI applications store **embeddings** — arrays of floats that capture
meaning — and look for the nearest ones to a query embedding.
ClickHouse stores embeddings as `Array(Float32)` and has distance
functions such as `cosineDistance` and `L2Distance`.

```sql
CREATE TABLE shop.docs
(
    id        UInt32,
    title     String,
    embedding Array(Float32),
    INDEX emb_idx embedding
        TYPE vector_similarity('hnsw', 'cosineDistance', 3)
)
ENGINE = MergeTree
ORDER BY id;

INSERT INTO shop.docs VALUES
    (1, 'cats',   [0.9, 0.1, 0.0]),
    (2, 'dogs',   [0.8, 0.3, 0.1]),
    (3, 'stocks', [0.0, 0.2, 0.9]),
    (4, 'bonds',  [0.1, 0.1, 0.95]);
```

The nearest documents to a query vector:

```sql
SELECT
    id,
    title,
    round(cosineDistance(embedding,
        [0.85, 0.2, 0.05]), 4) AS dist
FROM shop.docs
ORDER BY dist
LIMIT 2;
```

Real embeddings have hundreds or thousands of dimensions; the `3` in
the index definition is the dimension count. Without the index, the
query computes the distance to every row — exact, and fine for
millions of vectors. The `vector_similarity` index uses HNSW, an
approximate nearest-neighbour graph, to answer
`ORDER BY distance LIMIT k` queries over much larger sets.

The appeal of vector search in ClickHouse is combining it with
ordinary filters and aggregations in one SQL query.

```sql
DROP TABLE shop.docs;
```

## The ecosystem

### clickhouse local and chDB

You have used `clickhouse local` throughout this book. It is a
superb tool for files: converting CSV to Parquet, exploring a JSON
dump, or joining a local file with a remote table.

**chDB** embeds the same engine as a Python library:

```{.python .norun}
import chdb

print(chdb.query(
    "SELECT count() FROM file('events.parquet')", "Pretty"))
```

### Clients and drivers

Official clients exist for Python (`clickhouse-connect`), Go,
Java, JavaScript/TypeScript, Rust and C++, plus JDBC and ODBC drivers.
Most use the HTTP interface; some use the native protocol.

```{.python .norun}
import clickhouse_connect

client = clickhouse_connect.get_client(host='localhost')
result = client.query(
    'SELECT country, count() FROM shop.events GROUP BY country')
for row in result.result_rows:
    print(row)
```

### Visualisation and tools

- **Grafana** has an official ClickHouse data source, popular for
  observability.
- **Superset**, **Metabase**, **Tableau** and most BI tools connect
  via official connectors or JDBC/ODBC.
- **dbt** has a ClickHouse adapter for SQL transformations.
- **OpenTelemetry** collectors can export logs, metrics and traces to
  ClickHouse, the basis of several observability products.
- An **MCP server** lets AI assistants explore and query ClickHouse.

## Where to go next

- The official documentation: <https://clickhouse.com/docs>
- Release notes and blog: <https://clickhouse.com/blog>
- Source code and issues: <https://github.com/ClickHouse/ClickHouse>
- Example datasets in the docs, from NYC taxi rides to GitHub events,
  are great practice at scale.

The best way to learn is to load data you care about, ask it
questions, and watch `EXPLAIN` and the processed-rows count as you
change the schema.

## Summary

- The `JSON` type stores each path as its own column; use type hints
  and promote hot paths.
- Text indexes accelerate token search; bloom filter indexes are
  older alternatives.
- Vector search combines `Array(Float32)` embeddings, distance
  functions and an optional HNSW index.
- `clickhouse local`, chDB, official drivers and many integrations
  make ClickHouse easy to fit into existing stacks.

## Exercises

1. Insert a JSON log line where `user.id` is the string `"abc"`. What
   does `dynamicType(data.user.id)` return for that row?
2. Write a query on `shop.messages` that counts messages containing
   either `cart` or `order`.
3. Add a filter `WHERE id > 2` to the vector search. Which document is
   now closest?
4. Use `clickhouse local` to convert `/tmp/chbook-sample.csv` from
   chapter 2 into a Parquet file.
