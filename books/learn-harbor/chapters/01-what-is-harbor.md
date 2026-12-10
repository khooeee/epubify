# What Harbor Is

Testing a language model used to be simple. You asked it a question,
compared its answer to the right one, and counted. A thousand
questions gave you a score. The model never touched anything; it only
wrote text.

Agents changed that. An agent is a model in a loop with tools. It
reads a goal, runs a command, looks at the result, and decides what
to do next. It may install a package, edit a file, run the tests, see
them fail, and try again. Its answer is not a sentence. Its answer is
the state of the computer when it stops.

To test an agent, then, you need a computer for it to work in. That
computer must start the same way every time, or the scores mean
nothing. It must be thrown away afterwards, because the agent may
break it. And you need a way to look at what the agent left behind
and turn it into a number. Then you need to do all of that hundreds
of times, often in parallel, and keep records you can read later.

That is a lot of plumbing. Harbor is the plumbing.

## Where Harbor comes from

Harbor was built by the team behind Terminal-Bench, a well-known
benchmark of hard tasks that agents solve in a terminal. Running
Terminal-Bench taught them which parts of agent testing are the same
for every benchmark. They pulled those parts out into a framework
that runs any agent, with any model, on any task, in any sandbox.

Today Harbor runs Terminal-Bench and many other benchmarks. Teams
also use it to build their own private tests, and to produce the
rewards and transcripts that train new models.

## The pieces

Harbor has a small vocabulary. It pays to learn it well, because the
rest of the book uses these words exactly.

A **task** is one problem, stored as a folder. It has an instruction
for the agent, a description of the computer the agent works in, and
a test that scores the result. It can also hold a reference solution.

A **dataset** is a collection of tasks. Most benchmarks are datasets.

An **agent** is the program that tries to solve a task. Harbor knows
how to run many popular coding agents, and you can add your own.

A **sandbox** is the isolated computer where the agent works. Harbor
also calls it the **environment**. On a laptop it is a Docker
container. In the cloud it can be one of many hosted sandbox
services.

The **verifier** runs after the agent stops. It looks at the result
and writes a **reward**: a number, usually 1 for success and 0 for
failure, sometimes something in between.

A **trial** is one agent's attempt at one task. A **job** is a batch
of trials, run in parallel, with all their results saved to disk.

A **trajectory** is the record of what the agent said and did during
a trial: its messages, its commands, and what it saw.

## The life of a trial

Every trial follows the same steps, whatever the agent or the task.

First, Harbor builds the sandbox from the task's environment, usually
a Dockerfile, and starts it. Next, it sets up the agent. For an agent
such as Claude Code or Codex, that means installing it inside the
sandbox. Then the agent gets the task's instruction and works until
it is done or runs out of time.

When the agent stops, the verifier takes over. It runs the task's
test script, which writes a reward to a known file. Harbor reads the
reward, saves it with the logs and the trajectory, and deletes the
sandbox.

A job is this loop repeated. You pick the tasks, the agents, the
models and how many trials to run at once. Harbor does the rest and
writes everything to a folder called `jobs`.

## Why the reward is a number

A number can be averaged. Run an agent on a hundred tasks and the
mean reward is its score on that benchmark. Run two agents and you
can compare them.

A number can also be optimized. The same reward that scores an agent
can train one. Reinforcement learning needs exactly this: an
attempt, and a number that says how good it was. The trajectories
that Harbor saves can also become training examples. So a Harbor task
does double duty, as a test today and as training data tomorrow.

## Two agents that need no model

Harbor ships with dozens of agents. Most call a model and cost money
to run. Two do not, and you will use them constantly.

```console
harbor agent list | grep -E 'oracle|nop|claude|codex'
```

The **oracle** agent cheats on purpose. It runs the task's reference
solution instead of thinking. If the oracle does not score 1, the
task is broken: either the solution is wrong or the verifier is.

The **nop** agent does nothing at all. If nop scores anything but 0,
the verifier is too easy, since it passes a sandbox nobody touched.

Between them, oracle and nop check a task before any real agent sees
it. Every task in this book passes both.

## Summary

- Testing an agent means letting it act in a real computer, then
  scoring what it left behind.
- Harbor is the plumbing for that: sandboxes, agents, verifiers and
  parallel runs, with every result saved.
- A task is a folder with an instruction, an environment and a test.
  A dataset is a set of tasks.
- A trial is one agent on one task. A job is many trials.
- The verifier writes a numeric reward, which serves both evaluation
  and training.
- The oracle and nop agents need no model and check that a task can
  be solved and cannot be passed by doing nothing.

## Exercises

1. Why must the sandbox start the same way for every trial?
2. A task scores 1 with the oracle and 1 with nop. What is wrong?
3. What is the difference between a trial and a job?
4. Why might a training team care about the trajectory, not just the
   reward?
