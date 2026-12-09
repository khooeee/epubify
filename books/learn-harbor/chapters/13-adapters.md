# Adapting a Benchmark

Thousands of benchmarks exist already, in every format imaginable: a
CSV of questions, a folder of GitHub issues, a JSON file of puzzles,
each with its own scripts for running and scoring. Rewriting one by
hand as Harbor tasks would take weeks. Instead, you write a program
that does it. Harbor calls such a program an **adapter**.

This chapter writes a small adapter, then covers what makes a real
one trustworthy.

## The source

Suppose a colleague kept a list of quiz questions about our web log,
one JSON object per line. Each has an ID, a question, the answer,
and a command that computes the answer.

```{.json file="adapters/questions.jsonl"}
{"id": "count-404", "question": "How many requests returned 404 Not Found?", "answer": "23", "command": "awk '$9 == 404' /app/access.log | wc -l"}
{"id": "count-cart", "question": "How many requests were for the path /cart?", "answer": "64", "command": "awk '$7 == \"/cart\"' /app/access.log | wc -l"}
{"id": "count-clients", "question": "How many different client IP addresses appear in the log?", "answer": "5", "command": "awk '{print $1}' /app/access.log | sort -u | wc -l"}
```

The questions were written for a chatbot, which would be shown the
log and asked to reply. We want to turn each one into a Harbor task,
where an agent must find the answer itself, in a sandbox.

## The plan

An adapter makes the same few decisions for every item.

- **The instruction.** The original question rarely works as is. An
  agent needs to know where the input lives and where to put the
  answer. So the adapter wraps each question in a short template.
- **The environment.** All our questions share one log, so every task
  can use the same Dockerfile.
- **The verifier.** Each task compares the answer with the expected
  one. That is exactly what `count-errors` already does.
- **The solution.** The source has a command for each question, so
  the oracle can run it.

The shortest path is to start from a task we trust, `count-errors`,
and change what differs.

## The adapter

The first part holds the template task and the instruction wrapper.

```{.python file="adapters/logquiz.py"}
import json
import shutil
from pathlib import Path

TEMPLATE = Path("logbench/count-errors")
PROMPT = """/app/access.log is a web server log. {question}
Write the answer, and nothing else, to /app/answer.txt.
"""
```

Each task gets its own settings file. The name comes from the
question's ID, and the verifier is separate, as chapter 10 taught us.

```{.python .append file="adapters/logquiz.py"}
TOML = """artifacts = ["/app/answer.txt"]

[task]
name = "logquiz/{id}"

[verifier]
environment_mode = "separate"
"""
```

Making a task means copying the template and writing four files: the
settings, the instruction, the expected answer and the solution.

```{.python .append file="adapters/logquiz.py"}

def make_task(row, out):
    task = out / row["id"]
    shutil.copytree(TEMPLATE, task, dirs_exist_ok=True)
    (task / "task.toml").write_text(TOML.format(**row))
    (task / "instruction.md").write_text(PROMPT.format(**row))
    tests = task / "tests"
    (tests / "expected.txt").write_text(row["answer"] + "\n")
```

```{.python .append file="adapters/logquiz.py"}
    solve = task / "solution" / "solve.sh"
    solve.write_text(f"#!/bin/bash\n{row['command']}"
                     " > /app/answer.txt\n")
```

Finally, one task per line of the source.

```{.python .append file="adapters/logquiz.py"}


for line in open("adapters/questions.jsonl"):
    make_task(json.loads(line), Path("logquiz"))
```

## Running it

```console
python3 adapters/logquiz.py
ls logquiz
```

Three new tasks. Here is one of the generated instructions.

```console
cat logquiz/count-404/instruction.md
```

## Checking the conversion

An adapter can be wrong in quiet ways. A typo in the template, an
answer in the wrong format, a solution that only worked in the
original setup. The oracle catches most of these, because it runs
every converted solution against every converted test.

```console
harbor run -p logquiz -a oracle --job-name quiz
```

All three pass. Nop is worth running too, for the same reasons as
always. Had an answer been wrong in the source, the oracle would
have scored 0 on that task, and you would have found a bug in the
original benchmark. Converting benchmarks finds such bugs more often
than you would hope.

## Parity

The oracle proves that the tasks are solvable. It does not prove that
they measure the same thing as the original. Maybe the new wrapper
makes questions easier. Maybe the sandbox lacks a tool the original
setup had, and agents fail for that reason alone.

The way to check is a **parity experiment**. Run the same agent with
the same model on the original benchmark, using its own harness, and
on the Harbor version. If the scores agree, within the noise of a few
samples, the adaptation is faithful. If they disagree, find out why
before anyone publishes results.

Adapters contributed to Harbor include a record of their parity
experiments, so readers can see the evidence.

## Real adapters

Real adapters follow the same plan with more care. Harbor can set
one up for you. `harbor adapter init` starts an interactive wizard
that creates a project with a task template, an adapter class, a
README and a place for parity results. `harbor adapter review` checks
an adapter's structure and code.

```{.console .norun}
harbor adapter init
```

A few lessons from adapters that went well:

- **Keep the original data unchanged.** Download it, pin its version,
  and convert it. Never edit it by hand.
- **Write the task template as real files.** It is easier to read and
  review than strings in code.
- **Record what you changed.** Prompt changes, excluded items and the
  reasons belong in the README.
- **Generate, don't commit by hand.** Rerunning the adapter should
  reproduce every task exactly.
- **Check with oracle, nop and parity.** In that order.

## Summary

- An adapter is a program that converts an existing benchmark into
  Harbor tasks.
- It decides the instruction, environment, verifier and solution for
  each item, usually from one template.
- The oracle checks that every converted task is solvable, and often
  finds bugs in the source.
- A parity experiment checks that the Harbor version measures the
  same thing as the original.
- `harbor adapter init` sets up a full adapter project.

## Exercises

1. Why does the adapter wrap each question instead of using it as the
   instruction directly?
2. The oracle scores 0 on one converted task. Where could the bug be?
3. An agent scores 0.60 on the original benchmark and 0.45 on the
   Harbor version. What might explain the gap?
4. Why should rerunning an adapter reproduce every task exactly?
