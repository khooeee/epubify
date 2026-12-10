# Keeping It Safe

The shop is doing well. People rely on it now. This chapter is about
the dull, kind things you do for a database that matters: deciding who
may come in, making sure nobody can break it by accident, keeping a
spare, and glancing at it now and then.

None of it is difficult. Most disasters happen because nobody got
around to it.

## Who may come in

A new ClickHouse server has one user, called `default`, who may do
anything. Often it has no password. Fixing that is your first job.

Then give everyone a key of their own, that opens only the doors they
need. The person who draws the charts needs to read the shop's tables.
They don't need to delete them:

```{.sql .norun}
CREATE ROLE reader;
GRANT SELECT ON shop.* TO reader;

CREATE USER ana IDENTIFIED BY 'a-long-password'
    DEFAULT ROLE reader;
```

A **role** is a bundle of permissions with a name. Give people roles,
instead of permissions one by one. When somebody new joins, you hand
them `reader`, and you're finished.

Programs should have their own users too. If the chart program has its
own, and one night it starts asking terrible questions, you'll see its
name in the log.

You can be finer still. A **row policy** shows different people
different rows of the same table. The German office sees German
customers, and doesn't even know that others are there:

```{.sql .norun}
CREATE ROW POLICY germany ON shop.events
    FOR SELECT USING country = 'DE' TO berlin_office;
```

## Nobody means to break it

Most trouble isn't caused by villains. It's caused by a tired person
who leaves out a `WHERE`, and asks for a year of rows sorted by
something silly.

So set limits. They work like the fuses in a house. When one question
asks for too much, that question goes out, and the rest of the lights
stay on:

```{.sql .norun}
CREATE SETTINGS PROFILE gentle SETTINGS
    max_execution_time = 60,
    max_memory_usage = 10000000000
TO reader;
```

Nobody who holds the `reader` role may now run a question for longer
than a minute, or use more than ten gigabytes of memory. There are
**quotas** too, for limiting how many questions someone may ask in an
hour.

## Keeping a spare

Here is a sentence to remember: **a replica is not a backup**.

Replicas protect you when a machine dies. They don't protect you from
yourself. Delete the wrong table, and the deletion is copied, quickly
and faithfully, to every replica you have. That's their job.

A **backup** is a copy that does *not* follow along. It's a
photograph. It stays the same, whatever you do next:

```{.sql .norun}
BACKUP DATABASE shop TO S3('https://bucket.example/monday');
```

The first one copies everything. After that, you can point each
backup at the one before, and it will save only what is new. Because
parts never change, working out what's new is easy.

And now and then, take one of your backups and try to restore it, into
a spare database. A backup that nobody has ever restored is only a
hope.

## Glancing at the dials

ClickHouse keeps notes on its own health, in the `system` tables.
Five things are worth watching:

- **Parts.** If one partition's count keeps climbing, somebody is
  sending letters and not sacks. See chapter 9.
- **Delay.** How far behind is each replica? Usually, about a second.
- **Space.** A merge has to write the new part before it removes the
  old ones. A disk that's nearly full can't merge, and then everything
  goes wrong at once. Keep some room free.
- **Mutations** that have been running for days. One may be stuck.
- **Failures.** Are more questions failing than usual? What's the
  error?

You can ask for each of these with a short question. This one finds
the tables with the most parts:

```sql
SELECT table, count() AS parts
FROM system.parts
WHERE active AND database = 'shop'
GROUP BY table
ORDER BY parts DESC;
```

All quiet in our shop. In a real one, have a program ask, and let it
wake you only if an answer is bad.

## Growing older

A new ClickHouse comes out every month. You don't have to take every
one. Two a year are marked **LTS**, for long-term support, and are
looked after for a year. Many companies move from one of those to the
next.

Read the notes first. Upgrade one replica, and watch it for a day. The
others will carry on serving the shop. If it's happy, do the next.

If you changed any settings, put them in files of your own, in the
folders called `config.d` and `users.d`. Leave the files ClickHouse
came with alone. Then an upgrade can replace its files, and won't
touch yours.

## Summary

- Give the `default` user a password. Give people roles, and programs
  users of their own.
- Set limits on time and memory, so one bad question can't put all the
  lights out.
- A replica is not a backup. Make backups, and practise restoring
  them.
- Watch parts, delay, disk space, mutations and failures.
- Upgrade one replica at a time.

## Exercises

1. Someone drops the wrong table. You have three replicas and no
   backups. What can you get back?
2. Why give the chart program its own user, instead of sharing one?
3. Why does ClickHouse need free disk space even when no new data is
   arriving?
4. When was the last time you tested a backup of anything?
