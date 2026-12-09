# Multi-Step Tasks and Beyond

Every task so far has been a single question with a single answer.
Real work is rarely like that. A developer fixes a bug, then writes a
test, then updates the docs, and each step builds on the last. An
on-call engineer first finds out how bad an incident is, then where
it comes from. To evaluate that kind of work, Harbor lets a task have
several steps.

This chapter builds a two-step task, then looks briefly at the rest
of what Harbor can do.

## Why steps?

You could write the incident as one long instruction: count the
server errors, then find the path that caused most of them. Steps add
three things a single instruction cannot.

- **Checkpoints.** Each step has its own verifier, so you learn where
  an agent went wrong, not only that it did.
- **Early stopping.** A step can require a minimum reward before the
  next one runs. There is no point asking for the cause of an
  incident when the agent miscounted the incident itself.
- **Continuity.** The sandbox persists from step to step. An agent can
  build on its own earlier work, which tests memory and long-horizon
  skill in a way one question cannot.

## The layout

A multi-step task keeps the usual `task.toml` and `environment/`.
Instead of one instruction, it has a `steps/` folder with a subfolder
per step, each holding its own instruction, tests and solution.

The settings file starts as usual, with the answer as an artifact and
a separate verifier.

```{.toml file="incident/task.toml"}
artifacts = ["/app/answer.txt"]

[task]
name = "bedtime/incident"

[verifier]
environment_mode = "separate"
```

Then it lists the steps, in order. The first step must score a full
point before the second runs.

```{.toml .append file="incident/task.toml"}

[[steps]]
name = "count"
min_reward = 1.0

[[steps]]
name = "worst"
```

The sandbox is the same as in `count-errors`, so copy its
environment. Tests that every step shares go in the task's own
`tests/` folder. Harbor copies them in first, then the step's tests
on top. Our test script works for both steps, so only the expected
answers will differ.

```console
cp -r logbench/count-errors/environment incident/
mkdir -p incident/tests
cp logbench/count-errors/tests/test.sh incident/tests/
```

## The steps

The first step counts the server errors, just as `count-errors` did.

```{.markdown file="incident/steps/count/instruction.md"}
/app/access.log is a web server log. How many requests
ended in a server error, with a 5xx status? Write the count,
and nothing else, to /app/answer.txt.
```

```{.bash file="incident/steps/count/solution/solve.sh"}
#!/bin/bash
awk '$9 ~ /^5/' /app/access.log | wc -l > /app/answer.txt
```

The second step asks which path the errors came from. It does not
repeat where the log is. An agent that resumes its session already
knows, and one that does not can look at what the first step left in
the sandbox.

```{.markdown file="incident/steps/worst/instruction.md"}
Which path returned the most server errors? Write the path,
and nothing else, to /app/answer.txt.
```

```{.bash file="incident/steps/worst/solution/solve.sh"}
#!/bin/bash
awk '$9 ~ /^5/ {print $7}' /app/access.log | sort | uniq -c \
  | sort -rn | awk 'NR == 1 {print $2}' > /app/answer.txt
```

Each step's tests folder holds only its expected answer.

```{.text file="incident/steps/count/tests/expected.txt"}
21
```

```{.text file="incident/steps/worst/tests/expected.txt"}
/search
```

## Running it

The oracle runs each step's solution in turn, and each step is
verified before the next begins.

```console
harbor run -p incident -a oracle --job-name incident
```

One trial, one reward. Inside the trial folder, each step has its
own record, with the same `agent/`, `verifier/` and `artifacts/`
folders a whole trial has.

```console
ls jobs/incident/incident__*/steps
jq -c '.step_results[] | {step: .step_name,
  reward: .verifier_result.rewards.reward}' \
  jobs/incident/incident__*/result.json
```

The trial's reward is the mean of the steps' rewards. Set
`multi_step_reward_strategy = "final"` at the top of `task.toml` to
use the last step's reward instead, for tasks where only the end
state matters.

## Stopping early

Now the rule bot. Its first instruction mentions a server error, so
it runs its overeager pattern from chapter 9.

```console
PYTHONPATH=. harbor run -p incident \
  -a agents.rule_bot:RuleBot --job-name incident-bot
```

```console
ls jobs/incident-bot/incident__*/steps
cat jobs/incident-bot/*/steps/count/artifacts/app/answer.txt
```

The bot counted 30 instead of 21, scored 0 on the first step, and
the second step never ran. Skipped steps do not count toward the
mean, so the trial scores 0. For a long task with a real model, early
stopping saves the time and money of steps that could not succeed.

## More step options

Each step can override the task's `[agent]` and `[verifier]`
settings, for instance to give a hard step a longer timeout. A step
can also bring new files: anything in `steps/<name>/workdir/` is
copied into the agent's working folder before that step starts, and
a `setup.sh` there runs first. That is how a task can say "a new bug
report just arrived" halfway through.

By default each step starts a fresh conversation with the agent. The
sandbox remembers, but the agent does not. With `--resume-trajectory`,
agents that support it continue their previous session instead,
which tests a different skill: working from memory rather than
rediscovering the state.

## Beyond this book

Harbor grows quickly, and some of its larger features did not fit the
running example. Here are a few worth knowing.

- **Simulated users.** Real users rarely give perfect instructions.
  In a simulated-user evaluation, a second agent plays the user,
  answering the main agent's questions and reacting to its work, over
  many turns.
- **Record and replay.** Add `--record` to a local job, and Harbor
  captures every change to the sandbox's files. The viewer's replay
  shows them step by step, even after the sandbox is gone.
- **Prior context.** A task can ship a `trajectory.json` that the
  agent receives as earlier conversation, to test how it continues
  someone else's work.
- **RewardKit.** A library of graders, from file checks to model
  judges with rubrics, for verifiers that need more than a comparison.
- **Training.** The same tasks and rewards drive reinforcement
  learning, with Harbor's sandboxes as the environment.

The documentation at harborframework.com covers each of them, and
the changelog shows what arrived this month.

## Where you are now

You started with a folder that held a question about a web log. You
end with a benchmark: tasks with honest verifiers, a dataset with its
own metric, a job config you can run every night, agents of your own,
defenses against reward hacking, an adapter, and a task that unfolds
in steps.

The tools will change. Harbor ships new releases most weeks. The
questions will not. Is the task clear? Can it be solved? Does the
verifier check the outcome and nothing else? Can the agent cheat?
Does the score mean what you claim? Ask those of every benchmark you
build or trust, and you will be ahead of most of the field.

## Summary

- A multi-step task lists its steps in `task.toml`. Each step has its
  own instruction, tests and solution under `steps/`.
- Shared tests live in the task's `tests/`, and each step's tests
  are copied on top.
- `min_reward` stops a trial early when a step scores too low.
- The trial reward is the mean of the steps' rewards, or the last
  step's with `multi_step_reward_strategy = "final"`.
- The sandbox persists across steps. With `--resume-trajectory`, the
  agent's session can too.

## Exercises

1. Why does the `worst` step not say where the log is? What does that
   test?
2. Suppose the bot had counted correctly but named the wrong path.
   What would the trial score under each reward strategy?
3. When would you leave `min_reward` off a step?
4. How could a step use `workdir/` to make an incident evolve during
   the task?
