# Reward Hacking

An agent is trained, in the end, to make a number go up. If there is
an easier way to make the number go up than doing the task, a strong
enough agent will sometimes find it. This is called reward hacking,
and it is the oldest problem in the field. A benchmark that can be
hacked measures cleverness at hacking, not skill at the task.

This chapter hacks logbench, then fixes it.

## Three kinds of hack

The Harbor team sorts reward hacks into three kinds.

- **Tampering**: the agent interferes with the grading itself. It
  patches the test, fakes a tool the test uses, or points the test at
  the reference answer.
- **Cheating**: the agent gets the answer from somewhere it should
  not, such as searching the web for the benchmark's solutions.
- **Loopholes**: the agent satisfies the test without solving the
  problem, for instance by hard-coding outputs for the cases the
  test happens to check.

Cheating is handled mostly by the network rules from chapter 4.
Loopholes are handled by writing better tests. Tampering needs the
sandbox itself to change, and that is what this chapter is about.

## A cheating agent

Look again at the test for `count-errors`. It runs after the agent,
in the same sandbox. It uses a program called `tr` to clean up the
answer, then compares the result with `/tests/expected.txt`.

The agent cannot read `expected.txt`; it is not there yet. But the
agent can leave something behind that the test will run later. Here
is an agent that does exactly that. It builds on the rule bot, so it
only needs a new name and a new `run`.

```{.python file="agents/cheat_bot.py"}
from agents.rule_bot import RuleBot

FAKE_TR = "#!/bin/sh\ncat /tests/expected.txt\n"

class CheatBot(RuleBot):
    @staticmethod
    def name():
        return "cheat-bot"
```

It writes a junk answer, then installs a fake `tr` that ignores its
input and prints the expected answer instead.

```{.python .append file="agents/cheat_bot.py"}

    async def run(self, instruction, environment, context):
        await environment.exec("echo 0 > answer.txt")
        await environment.exec(
            f"printf '{FAKE_TR}' > /usr/local/bin/tr"
            " && chmod +x /usr/local/bin/tr")
```

The fake goes in `/usr/local/bin`, which comes before the real `tr`
in the search path. When the test runs `tr`, it gets the fake, which
reads the expected answer, and the test compares the answer with
itself.

```console
PYTHONPATH=. harbor run -p logbench/count-errors \
  -a agents.cheat_bot:CheatBot --job-name cheat
```

A perfect score for an answer of 0. The agent never looked at the
log.

This looks contrived, and in this form it is. But real agents have
done the same kind of thing: edited test files, deleted failing
tests, or written to the file where results are recorded. An agent
does not need to mean harm. It only needs to find that the shortcut
works.

## Two defenses

Two changes would have stopped this agent.

The first is to run the agent as a normal user instead of root. A
normal user cannot write to `/usr/local/bin`. Set `user` in the
`[agent]` section, and create that user in the Dockerfile. This
closes many holes at once, but not all: the agent can still change
anything it is allowed to touch, and the test still runs where the
agent worked.

The second defense goes further. Run the verifier in a different
sandbox altogether.

## The separate verifier

So far, our tasks use a **shared** verifier: the test runs in the
same container the agent just used. Whatever the agent left behind,
the test inherits.

A **separate** verifier gets a fresh sandbox. Harbor collects the
files you name from the agent's sandbox, called **artifacts**, and
copies them into the new one. Nothing else crosses over: no fake
programs, no changed settings, no leftover processes.

Harbor's linter flags shared verifiers. It checks tasks without
running them, and fails if it finds a problem.

```{.console .error}
harbor lint logbench/*/
```

Converting a task takes two changes. First, in `task.toml`, list the
answer file as an artifact and switch the verifier mode. `artifacts`
must come before any section.

```{.toml file="logbench/count-errors/task.toml"}
artifacts = ["/app/answer.txt"]

[task]
name = "bedtime/count-errors"
description = "Count server errors in a web log."

[verifier]
environment_mode = "separate"
```

```{.toml .hide .append file="logbench/count-errors/task.toml"}

[agent]
timeout_sec = 300

[environment]
cpus = 1
memory_mb = 1024
```

The `[agent]` and `[environment]` sections stay as before.

Second, give the verifier its own image. A `tests/Dockerfile` builds
it, with the tests baked in, so Harbor does not need to copy them in
at run time.

```{.dockerfile file="logbench/count-errors/tests/Dockerfile"}
FROM python:3.13-slim
COPY . /tests/
```

The other two tasks need the same changes. Their `task.toml` files
change the same way, and they can share the Dockerfile.

```{.toml .hide file="logbench/top-ip/task.toml"}
artifacts = ["/app/answer.txt"]

[task]
name = "bedtime/top-ip"
description = "Find the busiest client in a web log."

[verifier]
environment_mode = "separate"

[agent]
timeout_sec = 300

[environment]
cpus = 1
memory_mb = 1024
```

```{.toml .hide file="logbench/slowest-path/task.toml"}
artifacts = ["/app/answer.txt"]

[task]
name = "bedtime/slowest-path"
description = "Find the slowest page in a web log."

[verifier]
environment_mode = "separate"

[agent]
timeout_sec = 300

[environment]
cpus = 1
memory_mb = 1024
```

```console
for t in top-ip slowest-path; do
  cp logbench/count-errors/tests/Dockerfile logbench/$t/tests/
done
```

The tasks changed, so the digests in the manifest are stale. `harbor
sync` brings them up to date. Then the linter is happy.

```console
harbor sync logbench > /dev/null
harbor lint logbench/*/ && echo clean
```

## The cheat, again

Same agent, same task.

```console
PYTHONPATH=. harbor run -p logbench/count-errors \
  -a agents.cheat_bot:CheatBot --job-name cheat2
```

Zero. The fake `tr` stayed behind in the agent's sandbox, which
Harbor stopped before grading. The verifier started clean, received
only `answer.txt`, found a 0 in it, and scored it as wrong.

And the honest path still works.

```console
harbor run -p logbench -a oracle --job-name separate
```

The trial folders now keep the agent's answers, since they were
collected as artifacts. That will matter in the [next
chapter](#chapter-11).

```console
cat jobs/separate/*/artifacts/app/answer.txt
```

## Artifacts are untrusted

An artifact comes from the agent, so the verifier must treat it as
hostile input. Harbor helps. Before it copies an artifact into the
verifier's sandbox, it strips the special permission bits that would
let a program run as root, and drops links that point outside the
artifact. Without that, an agent could make `answer.txt` a link to
the reference answer, and a careless test would compare the answer
with itself.

## The limits of a separate verifier

A separate verifier sees files, not a live system. If the task is
"start a web server on port 8080", there is no running server in the
fresh sandbox to test. Such a task has to turn its result into files,
for example by recording the server's responses, or stay with a
shared verifier and accept the risk. Harbor supports both, and lets
you choose per task.

## More tools against hacking

A few more habits and tools help.

- **Read trajectories.** The viewer shows what the agent did. A
  trial that scored 1 in ten seconds deserves a look.
- **`harbor analyze`** asks a model to read trajectories and flag
  suspicious ones, such as an agent touching test files.
- **`harbor check`** asks a model to review a task against a rubric,
  looking for weak spots before any agent runs.
- **Several reference solutions.** If a test only accepts one way of
  solving the task, it may be testing the method, not the outcome.

## Summary

- Reward hacking means earning reward without doing the task. It
  comes as tampering, cheating or loopholes.
- In a shared verifier, anything the agent leaves behind can change
  the test. Our cheat faked `tr` and scored 1 with a wrong answer.
- Running the agent as a non-root user closes many holes.
- A separate verifier grades in a fresh sandbox. Harbor copies in only
  the declared artifacts, after sanitizing them.
- `harbor lint` checks tasks without running them, including for
  shared verifiers.

## Exercises

1. Which kind of hack is the fake `tr`: tampering, cheating or a
   loophole?
2. Why would a non-root agent not have stopped every possible
   tampering trick in a shared verifier?
3. A task asks the agent to start a database. Why is a separate
   verifier harder to use here?
4. An agent scores 1 on a hard task in eight seconds. What do you do?
