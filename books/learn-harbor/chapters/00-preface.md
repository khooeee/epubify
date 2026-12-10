# Preface {.unnumbered}

An AI agent is a model that acts. It runs commands, edits files and
tries again when something breaks. To know if an agent is any good,
you have to watch it work on real problems, in a real computer, many
times over, and score what it leaves behind.

Harbor is a framework for exactly that. You describe a problem as a
small folder called a task. Harbor starts a fresh sandbox, hands the
task to an agent, lets it work, and then runs your checks to produce
a score. It can do this for thousands of tasks at once, with any
agent and any model, on your laptop or in the cloud.

This book teaches Harbor from the first task to a small benchmark of
your own. It is written to be read away from a screen. The prose
carries every idea. The code is short and shows the idea; you never
need to type it in.

## Who this book is for {.unnumbered}

You know your way around a terminal. You have heard of Docker and
know that a Dockerfile describes a container. You can read a few
lines of Python and shell. You do not need to know anything about
evaluating models or agents.

## The running example {.unnumbered}

The book builds one thing: **logbench**, a tiny benchmark about a web
server log. A log file sits in the sandbox. Each task asks the agent
a question about it, such as "how many requests failed?" The agent
writes its answer to a file, and a checker scores it.

The benchmark grows chapter by chapter. It starts as one task. It
becomes a dataset of three, gains a custom scoring rule, faces an
agent that cheats, and gets hardened against it. Along the way you
write two agents of your own, convert a set of questions into tasks,
and build a task with more than one step.

## How the book is organised {.unnumbered}

1. **The basics** (chapters 1–5): what Harbor is, your first task,
   reading the results, the sandbox, and the verifier that scores
   the work.
2. **Running evaluations** (chapters 6–9): datasets and metrics, jobs
   and config files, real agents with real models, and writing your
   own agent.
3. **Getting it right** (chapters 10–11): reward hacking, separate
   verifiers, trajectories, and regrading old runs.
4. **Going further** (chapters 12–14): sharing tasks through Harbor
   Hub, adapting an existing benchmark, and multi-step tasks.

Each chapter ends with a summary and a few questions to think about.
The answers are in the last appendix.

## Following along {.unnumbered}

Every runnable example was tested with **Harbor 0.28.0** and Docker
29.10 on a Mac in December 2026. The output you see is the real
output, captured when the book was built. Install the same version
with uv:

```bash
uv tool install harbor==0.28.0
```

Then check it:

```console
harbor --version
```

Two small edits keep the output readable. Harbor gives every run a
random seven-letter suffix, shown here as `xxxxxxx`. Harbor also
draws boxes around its tables; the book keeps the rows and drops the
borders. Long output is cut short with `...`.

Some examples need an API key, a cloud account or the internet. Those
show the command with no output, and are there to read, not run.

## A note on versions {.unnumbered}

Harbor moves fast. It shipped over two hundred releases in 2026, and
its task format has its own version number. The core ideas in this
book have held steady through all of them: a task is a folder, an
agent works in a sandbox, a verifier writes a reward, and a job runs
many trials. Flags and defaults change more often. When a detail
matters, run `harbor <command> --help` and check the docs at
<https://docs.harborframework.com>.
