# Your First Task

A task is a folder. Everything Harbor needs to test an agent on one
problem lives inside it, and nothing outside it matters. In this
chapter you write one by hand, file by file, and run it.

The problem is simple on purpose. A web server has written a log.
Some requests failed with a server error. How many?

## What a task looks like

Harbor can make an empty task for you. It fills in each file with a
template and a comment saying what goes there.

```console
harbor init bedtime/hello --task -o scratch > /dev/null
find scratch -type f | sort
```

The name `bedtime/hello` has two parts, an organization and a task
name, like a package on a registry. Ignore the README and the extra
files under `tests/` for now; they come up in later chapters. The
core is five parts:

- `instruction.md` is what the agent is asked to do.
- `task.toml` holds the task's name and settings.
- `environment/` describes the sandbox, usually with a Dockerfile.
- `solution/solve.sh` is a reference solution.
- `tests/test.sh` scores the result.

Let's throw the template away and write our own, so you see each
piece on its own.

```console
rm -rf scratch
```

## The data

Every task in this book uses the same log file. It has four hundred
lines, one per request, made by a small script so that it is the
same every time. Here are the first two lines.

```{.python .hide file="tools/make_log.py"}
import hashlib


def h(i, salt):
    digest = hashlib.sha256(f"{salt}{i}".encode()).hexdigest()
    return int(digest, 16)


IPS = ["203.0.113.7", "198.51.100.23", "192.0.2.41",
       "203.0.113.99", "198.51.100.5"]
PATHS = ["/", "/login", "/search", "/cart", "/checkout", "/api/items"]
for i in range(400):
    busy = h(i, "w") % 3 == 0
    ip = IPS[min(h(i, "ip") % 9, 4) if busy else h(i, "ip") % 5]
    path = PATHS[h(i, "p") % 6]
    r = h(i, "s") % 100
    status = 500 if r < 4 else 503 if r < 6 else 404 if r < 12 else 200
    ms = 20 + h(i, "t") % 200 + (400 if path == "/checkout" else 0)
    m, s = divmod(i * 7, 60)
    size = 512 + h(i, "b") % 4000
    print(f'{ip} - - [09/Dec/2026:10:{m:02d}:{s:02d} +0000] '
          f'"GET {path} HTTP/1.1" {status} {size} {ms}')
```

```{.console .hide}
mkdir -p logbench/count-errors/environment
python3 tools/make_log.py > logbench/count-errors/environment/access.log
```

```console
head -2 logbench/count-errors/environment/access.log
```

Each line has the client's IP address, the time, the request, the
status code, the size of the response in bytes, and the time taken
in milliseconds. A status of 500 or above is a server error.

## The instruction

The instruction is the only thing the agent is told. Write it like a
good ticket: say where the input is, what to compute, and exactly
where and how to write the answer. A vague instruction makes a vague
test, and a good agent will fail it for the wrong reason.

```{.markdown file="logbench/count-errors/instruction.md"}
/app/access.log is a web server log. Count the requests that
failed with a server error (any 5xx status). Write the count,
and nothing else, to /app/answer.txt.
```

## The settings

`task.toml` names the task and sets its limits. The name uses the
same `org/name` form as before. The agent gets five minutes; if it is
still working after that, Harbor stops it.

```{.toml file="logbench/count-errors/task.toml"}
[task]
name = "bedtime/count-errors"
description = "Count server errors in a web log."

[agent]
timeout_sec = 300
```

There are many more settings, for memory, network access, the
verifier and more. Every one has a sensible default, so a task only
lists what it changes.

## The environment

The environment is the agent's computer. Here it is a Dockerfile: a
small Python image, a working folder called `/app`, and the log
copied in. Harbor builds the image from the `environment/` folder,
so the log must sit next to the Dockerfile.

```{.dockerfile file="logbench/count-errors/environment/Dockerfile"}
FROM python:3.13-slim
WORKDIR /app
COPY access.log /app/access.log
```

Keep the environment as small as the task allows. Every tool you add
is a tool the agent might use, and every download is a chance for the
build to break on a different day.

## The solution

The reference solution is a shell script that solves the task. Only
the oracle agent runs it. It proves that the task can be solved in
this environment, and that the test accepts a correct answer.

```{.bash file="logbench/count-errors/solution/solve.sh"}
#!/bin/bash
awk '$9 ~ /^5/' /app/access.log | wc -l > /app/answer.txt
```

The ninth field of each line is the status. The script keeps the
lines whose status starts with 5, counts them, and writes the count.

## The test

The test is a script that writes a reward. Ours compares the agent's
answer with the expected one, which we store next to the script.

```{.text file="logbench/count-errors/tests/expected.txt"}
21
```

```{.bash file="logbench/count-errors/tests/test.sh"}
#!/bin/bash
answer=$(tr -d '[:space:]' < /app/answer.txt)
if [ "$answer" = "$(cat /tests/expected.txt)" ]; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
```

Two paths matter. Harbor copies the `tests/` folder into the sandbox
at `/tests`, and it reads the reward from `/logs/verifier/reward.txt`.
Whatever number lands there is the score. The script's exit code does
not matter; only the reward file does.

Harbor copies `tests/` in only after the agent has stopped. The agent
never sees `expected.txt`, so it cannot simply copy the answer.

## Run it

Now the moment of truth. `harbor run` starts a job. `-p` points at a
task, `-a` picks the agent, and `--job-name` names the folder where
the results go.

```console
harbor run -p logbench/count-errors -a oracle --job-name first
```

Harbor built the image, started a container, ran the solution, ran
the test and deleted the container. The oracle scored 1. That proves
the task can be solved and the test accepts a correct answer.

Now the other half of the check. The nop agent does nothing.

```console
harbor run -p logbench/count-errors -a nop --job-name nop
```

Nop scored 0. With no answer file, the test fails, as it should. Our
first task passes both checks and is ready for a real agent.

## Summary

- A task is a folder with `instruction.md`, `task.toml`, an
  `environment/`, a `solution/` and a `tests/` folder.
- `harbor init` makes an empty task to fill in.
- The instruction is all the agent sees, so make it precise about
  inputs and the shape of the answer.
- The test writes a number to `/logs/verifier/reward.txt`. That
  number is the score.
- Tests are copied in after the agent stops, at `/tests`.
- `harbor run -p <task> -a <agent>` runs a job. Check every new task
  with the oracle and with nop.

## Exercises

1. Why does the instruction say "and nothing else"?
2. The oracle scores 0 on a new task. Name two things that could be
   wrong.
3. Why does the log live in `environment/` and not in `tests/`?
4. The test strips spaces and newlines from the answer. What agent
   mistake does that forgive, and is that fair?
