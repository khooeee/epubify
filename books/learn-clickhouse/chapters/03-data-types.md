# Data Types

ClickHouse is strict about types, and type choice matters more than in
most databases. Smaller types mean less data to read, better
compression and faster queries. This chapter tours the types you will
use most and the rules for picking between them.

`toTypeName()` tells you the type of any expression. It is the best
way to explore:

```sql
SELECT
    toTypeName(1) AS one,
    toTypeName(300) AS three_hundred,
    toTypeName(-1) AS minus_one,
    toTypeName(1.5) AS one_and_half,
    toTypeName('abc') AS abc
FORMAT Vertical;
```

ClickHouse picks the smallest type that fits a literal.

## Integers

Integers come signed (`Int8` … `Int256`) and unsigned (`UInt8` …
`UInt256`). The number is the bit width:

| Type | Range |
|---|---|
| `UInt8` | 0 to 255 |
| `UInt16` | 0 to 65,535 |
| `UInt32` | 0 to about 4.3 billion |
| `UInt64` | 0 to about 1.8 × 10^19 |
| `Int32` | about ±2.1 billion |
| `Int64` | about ±9.2 × 10^18 |

Arithmetic widens types to avoid overflow, but conversion functions
wrap silently. Use the `OrNull` or `OrZero` variants when parsing
untrusted input:

```sql
SELECT
    toTypeName(toUInt8(200) + toUInt8(100)) AS sum_type,
    toUInt8(300) AS wrapped,
    toUInt8OrNull('300') AS safe
FORMAT Vertical;
```

`Bool` exists too. It is stored as a `UInt8` holding 0 or 1.

## Floats and decimals

`Float32` and `Float64` are IEEE floating-point numbers: fast, but
inexact. `Decimal(P, S)` stores exact values with `P` total digits and
`S` digits after the point. Use decimals for money:

```sql
SELECT
    0.1 + 0.2 AS float_sum,
    toDecimal64(0.1, 2) + toDecimal64(0.2, 2) AS decimal_sum
FORMAT Vertical;
```

Our `revenue` column is `Decimal(10, 2)`: up to 99,999,999.99.

## Strings

`String` holds any sequence of bytes of any length. There is no
`VARCHAR(n)`; length limits are not needed. Strings are usually UTF-8,
but ClickHouse does not enforce it. Byte-oriented functions such as
`length()` have UTF-8 counterparts such as `lengthUTF8()`:

```sql
SELECT
    length('naïve') AS bytes,
    lengthUTF8('naïve') AS characters,
    upperUTF8('naïve') AS upper;
```

`FixedString(N)` holds exactly `N` bytes. It suits fixed-width codes
such as ISO country codes or hashes, but `String` is usually fine.

### LowCardinality

`LowCardinality(String)` stores each distinct value once in a
dictionary and replaces values with small integer positions. For
columns with a limited set of values — countries, device types,
status codes, event names — it reduces storage and speeds up
filtering and grouping.

Compare the two encodings on our `country` column:

```sql
CREATE TABLE shop.lc_test
(
    plain String,
    lc    LowCardinality(String)
)
ENGINE = MergeTree
ORDER BY tuple();

INSERT INTO shop.lc_test
SELECT country, country FROM shop.events;

SELECT
    name,
    formatReadableSize(data_uncompressed_bytes) AS raw,
    formatReadableSize(data_compressed_bytes) AS on_disk
FROM system.columns
WHERE database = 'shop' AND table = 'lc_test';
```

`ORDER BY tuple()` means "don't sort"; we will meet it again.

The rule of thumb: use `LowCardinality` when a column has fewer than
about 10,000 distinct values. Above that, the dictionary itself gets
expensive. It also works with other types, such as
`LowCardinality(Nullable(String))`.

```sql
DROP TABLE shop.lc_test;
```

## Enums

`Enum8` and `Enum16` map named values to integers:

```{.sql .norun}
status Enum8('active' = 1, 'paused' = 2, 'deleted' = 3)
```

Inserting a value not in the list is an error, which is useful
validation. Adding a value later needs an `ALTER TABLE`. Many teams
prefer `LowCardinality(String)` for flexibility.

## Dates and times

| Type | Precision | Range |
|---|---|---|
| `Date` | day | 1970 to 2149 |
| `Date32` | day | 1900 to 2299 |
| `DateTime` | second | 1970 to 2106 |
| `DateTime64(p)` | 10^-p seconds | 1900 to 2299 |

`DateTime` is stored as a Unix timestamp. A time zone, written as
`DateTime('UTC')`, only affects how values are displayed and parsed.
Without one, the server's time zone is used. **Always set the time
zone explicitly**; it avoids a whole class of bugs.

ClickHouse has a rich library of date functions:

```sql
WITH toDateTime('2026-03-01 12:34:56', 'UTC') AS t
SELECT
    toTimeZone(t, 'Asia/Tokyo') AS tokyo,
    toStartOfHour(t) AS hour,
    toStartOfMonth(t) AS month,
    toMonday(t) AS week_start,
    toYYYYMM(t) AS yyyymm,
    dateDiff('day', toDate('2026-01-01'), t) AS days_in
FORMAT Vertical;
```

`toStartOf*` functions are the workhorses of time-series analysis.
To count events per week:

```sql
SELECT toMonday(event_time) AS week, count() AS events
FROM shop.events
GROUP BY week
ORDER BY week
LIMIT 4;
```

Use `DateTime64(3)` when you need milliseconds, for example for
logs and traces.

## Nullable

By default, columns cannot hold `NULL`. A missing value becomes the
type's default: 0, an empty string, or `1970-01-01`.

`Nullable(T)` allows `NULL`, but it is not free. ClickHouse stores an
extra column of null flags alongside the data, and the column cannot
be part of the sorting key by default. Aggregate functions skip
`NULL`s:

```sql
SELECT
    avg(x) AS average,
    count(x) AS non_null,
    count() AS all_rows
FROM (SELECT arrayJoin([1, NULL, 3]) AS x);
```

Prefer a sentinel default (0, empty string) unless you really must
tell "missing" apart from "zero".

## Network and identifier types

`UUID`, `IPv4` and `IPv6` store these values compactly and come with
helper functions:

```sql
SELECT
    toIPv4('10.1.2.3') AS ip,
    isIPAddressInRange('10.1.2.3', '10.0.0.0/8') AS internal,
    generateUUIDv4(1) != generateUUIDv4(2) AS unique_ids;
```

The arguments to `generateUUIDv4` are ignored. They are there because
ClickHouse evaluates identical expressions once per row, so
`generateUUIDv4() != generateUUIDv4()` would compare a value with
itself and return 0. The same trick applies to `rand()`.

## Composite types

### Array

`Array(T)` holds a list of values of one type. Arrays are indexed from
**1**:

```sql
WITH [10, 20, 30] AS a
SELECT
    a[1] AS first,
    length(a) AS len,
    has(a, 20) AS has_20,
    arrayMap(x -> x * 2, a) AS doubled;
```

Arrays are powerful in ClickHouse. Chapter 5 shows how to use them for
funnels and per-row calculations.

### Tuple

`Tuple(T1, T2, ...)` groups values of different types. Elements can be
named:

```sql
SELECT
    tuple(1, 'x').2 AS by_position,
    CAST((7, 'pro'), 'Tuple(id UInt8, plan String)').plan
        AS by_name;
```

### Map

`Map(K, V)` stores key–value pairs, ideal for attributes that vary
per row such as tags or labels:

```sql
WITH map('env', 'prod', 'region', 'eu') AS labels
SELECT
    labels['region'] AS region,
    mapKeys(labels) AS keys;
```

Looking up one key reads the whole map, so promote frequently used
keys to real columns.

### Nested

`Nested` declares a group of arrays of equal length, such as the items
in an order. Under the hood it is just several `Array` columns. Newer
schemas often use `Array(Tuple(...))` or `JSON` instead.

## Semi-structured data: JSON, Variant and Dynamic

The `JSON` type stores JSON documents and splits each path into its
own column automatically, so querying `data.user.id` reads only that
path:

```sql
SELECT
    '{"user": {"id": 42}, "tags": ["a", "b"]}'::JSON AS doc,
    doc.user.id AS user_id,
    toTypeName(doc.user.id) AS path_type;
```

`Variant(T1, T2, ...)` holds one of several types per row, and
`Dynamic` holds any type. Chapter 13 covers these in depth.

## Column defaults

Columns can be computed instead of supplied:

- `DEFAULT expr` — used when an insert omits the column.
- `MATERIALIZED expr` — always computed on insert, stored, and not
  returned by `SELECT *`.
- `ALIAS expr` — computed at query time, never stored.

```sql
CREATE TABLE shop.signups
(
    email  String,
    ts     DateTime('UTC') DEFAULT now(),
    domain String MATERIALIZED domainWithoutWWW(
               concat('http://', splitByChar('@', email)[2])),
    month  UInt32 ALIAS toYYYYMM(ts)
)
ENGINE = MergeTree
ORDER BY ts;

INSERT INTO shop.signups (email, ts)
VALUES ('ana@example.com', '2026-02-10 09:00:00');

SELECT email, domain, month FROM shop.signups;
```

```sql
DROP TABLE shop.signups;
```

## Choosing types: a checklist

1. Use the **smallest integer** that safely fits. Ages fit `UInt8`.
2. Use **`LowCardinality(String)`** for repeated categorical strings.
3. Use **`Decimal`** for money, **`Float`** for measurements.
4. Use **`DateTime('UTC')`** or `DateTime64(3, 'UTC')` for
   timestamps; use `Date` when you only need the day.
5. Avoid **`Nullable`** unless `NULL` carries meaning.
6. Use **`Map` or `JSON`** for sparse attributes, but promote hot
   keys to columns.

You can check how much each column costs:

```sql
SELECT
    name,
    type,
    formatReadableSize(data_compressed_bytes) AS on_disk
FROM system.columns
WHERE database = 'shop' AND table = 'events'
ORDER BY data_compressed_bytes DESC;
```

## Summary

- ClickHouse has many precise types. Smaller types make faster
  queries.
- `LowCardinality(String)` is the go-to type for categorical text.
- Set time zones explicitly on `DateTime` columns.
- `Nullable` has a cost; prefer defaults.
- Arrays, tuples, maps and JSON cover nested and semi-structured data.

## Exercises

1. What type does `toTypeName(1000000)` report? Why not `UInt64`?
2. A `status` column has five values. Which type would you choose,
   and why?
3. Write a query that counts events per day for the first week of
   January 2026.
4. Using `arrayFilter`, return only the even numbers from
   `[1, 2, 3, 4, 5, 6]`.
