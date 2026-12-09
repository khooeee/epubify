# From Tasks to a Dataset

One task tells you very little. An agent might pass it by luck, or
fail it because of one quirk. A benchmark earns trust by asking many
different questions and averaging the answers. In Harbor, a set of
tasks is a dataset.

This chapter adds a third task, turns logbench into a dataset, and
runs all of it at once.

## A third task

The new task asks which client sent the most requests. Copy the
first task again, then change what differs.

```console
cp -r logbench/count-errors logbench/top-ip
```

```{.markdown file="logbench/top-ip/instruction.md"}
/app/access.log is a web server log. Find the client IP address
that made the most requests. Write that address, and nothing
else, to /app/answer.txt.
```

```{.toml file="logbench/top-ip/task.toml"}
[task]
name = "bedtime/top-ip"
description = "Find the busiest client in a web log."

[agent]
timeout_sec = 300
```

```{.toml .hide .append file="logbench/top-ip/task.toml"}

[environment]
cpus = 1
memory_mb = 1024
```

The solution counts requests per address and keeps the top one.

```{.bash file="logbench/top-ip/solution/solve.sh"}
#!/bin/bash
awk '{print $1}' /app/access.log | sort | uniq -c \
  | sort -rn | awk 'NR == 1 {print $2}' > /app/answer.txt
```

```{.text file="logbench/top-ip/tests/expected.txt"}
198.51.100.5
```

The test script is the one copied from `count-errors`. It compares
the answer with `expected.txt` as plain text, which works just as
well for an address as for a number. Reusing a verifier across tasks
is common; whole benchmarks share one test script and differ only in
their data.

## A folder of tasks is a dataset

The simplest dataset is a folder of task folders. Ours already is.

```console
ls logbench
```

Point `harbor run` at the folder instead of one task, and it runs
every task inside.

```console
harbor run -p logbench -a oracle --job-name all
```

The heading now says `logbench` instead of `adhoc`, because the
tasks came from a dataset named after the folder. Three trials ran,
one per task, at the same time. All three scored 1, so every task is
solvable.

Run nop over the whole set too. One command now checks that every
task rejects an empty answer.

```console
harbor run -p logbench -a nop --job-name all-nop
```

## Picking some of the tasks

A real benchmark may hold hundreds of tasks. While you work on one,
or try out a new agent, you rarely want them all. Three flags pick a
subset by name.

- `-i` includes tasks whose names match a pattern.
- `-x` excludes tasks whose names match a pattern.
- `-l` caps the number of tasks, after the other filters.

```console
harbor run -p logbench -a oracle -i 'top-*' --job-name top
```

Patterns use shell-style wildcards. `-l 20` is handy for a quick look
at a big benchmark: you see how an agent behaves on twenty tasks
before paying for five hundred.

## A dataset manifest

A folder works until you want two datasets that share tasks. Say you
want a "quick" set of ten tasks and a "full" set of three hundred.
Copying the ten into a second folder means fixing every bug twice.

A manifest solves this. It is a file called `dataset.toml` that
lists tasks by name, instead of holding them. Harbor can write one
for an existing folder.

```console
harbor init bedtime/logbench --dataset -o logbench > /dev/null
```

Harbor looked inside the folder and added every task it found. The
manifest gives the dataset a name and a version, and records each
task with a digest.

```console
grep -A1 '^\[\[tasks' logbench/dataset.toml
```

The digest is a fingerprint of the task folder, like the one in a
job's lock file. If someone edits a task, its digest no longer
matches. That is how a published dataset guarantees that version
1.0.0 always means exactly the same tasks. After you change a task,
`harbor sync` updates the digests.

Two more commands edit a manifest: `harbor dataset add` and
`harbor dataset remove`. Each takes a task folder, or another
manifest, so one dataset can be built from parts of others.

## Datasets that are benchmarks

Most public benchmarks reach Harbor as datasets: Terminal-Bench,
SWE-Bench Verified and many more. Chapter 12 covers how to find and
run them, and how to publish your own. The ideas are the same as for
logbench, just with more tasks.

A good dataset has a few qualities worth aiming for.

- **Variety.** Tasks that test different skills, so that a score
  reflects general ability and not one trick.
- **A spread of difficulty.** If every task is easy, all good agents
  score 1 and the benchmark cannot tell them apart. If every task is
  impossible, all score 0. The useful range is in between.
- **Independence.** Each task stands alone, so that tasks can run in
  any order, on any machine, at the same time.
- **Stable versions.** Once people publish scores on version 1.0.0,
  it never changes. Fixes go into 1.0.1.

## Summary

- A dataset is a collection of tasks. The simplest is a folder of
  task folders.
- `harbor run -p <folder>` runs every task in the folder.
- `-i`, `-x` and `-l` choose which tasks run.
- `dataset.toml` is a manifest that names tasks and pins each with a
  digest. `harbor init --dataset` writes one, and `harbor sync` keeps
  the digests current.
- A useful benchmark has varied, independent tasks of mixed
  difficulty, and versions that never change once published.

## Exercises

1. Why is running nop across a whole dataset a good habit?
2. You have 300 tasks and want a 30-task subset that stays in sync
   with fixes. Would you copy folders or use a manifest? Why?
3. A benchmark's top five agents all score above 0.97. What does that
   tell you about the benchmark?
4. Why must tasks in a dataset not depend on each other?
