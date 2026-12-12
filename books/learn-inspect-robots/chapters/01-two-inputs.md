# Two Inputs

When you test a language model, one thing is under test: the model.
You hold the questions fixed, swap the model, and compare the scores.
A robot test has a second moving part. The program that decides what
to do runs on a body, in a world, and the body matters as much as the
program. The same program can grasp a cup on one arm and miss it on
another arm with a shorter reach.

Inspect Robots is built around that fact. Every evaluation has two
inputs, kept apart so either can be swapped. This chapter names them
and runs a first evaluation in a toy world.

## The brain and the body

The first input is the **policy**, the brain. It looks at an
observation, which bundles what the robot can sense right now: camera
images, joint readings, and the instruction it was given. It answers
with actions, the commands that move the robot. A policy can be a
large vision-language-action model, usually shortened to VLA. It can
be a language model calling tools. It can be twenty lines of Python
that you wrote yourself.

The second input is the **embodiment**, the body and its world, which
may be a physical arm or a simulated one. It reports what it senses,
moves when told to, and knows its own limits: how many numbers an action
has, what they mean, how fast it can be commanded, and how to put
everything back for the next try.

Neither input knows how the other works. Inside Inspect Robots, both
are protocols, which in Python means "any class with these methods
and attributes". You don't have to inherit from anything. You can
wrap a model or a simulator you already have.

## The test itself

The third thing you write is the **task**: what to evaluate, but not
on what. A task lists scenes, which are the starting conditions to try,
each with an instruction. It says how to score a try and how long a
try may last.

The `eval` function joins the three. It first checks that the policy
and embodiment fit each other. Then, for each scene, it resets the
embodiment, lets the policy and embodiment take turns until the try
ends, scores the result, and finally writes a log to disk. One try at
one scene is called a **trial**.

## A first run

Inspect Robots ships with a toy world called CubePick. It is a flat
square table, one unit on a side. A dot, standing in for the robot's
hand, starts near one corner. A cube sits somewhere in the far corner.
Each action moves the dot a short way left or right and up or down.
The trial succeeds when the dot gets close enough to the cube.

It comes with a scripted policy that knows where the cube is and
walks straight to it. Here are the pieces:

```python
from inspect_robots import Scene, Task, eval
from inspect_robots.mock import CubePickEmbodiment
from inspect_robots.mock import ScriptedPolicy
from inspect_robots.scorer import success_at_end
```

The task has one scene. Its scorer gives 1 when the trial ended in
success and 0 otherwise, and the trial may take at most 50 steps:

```python
task = Task(
    name="nightshift-reach",
    scenes=[Scene(id="first", instruction="reach the cube")],
    scorer=success_at_end(),
    max_steps=50,
)
```

That is the first draft of nightshift. Now run it:

```python
(log,) = eval(task, ScriptedPolicy(), CubePickEmbodiment())
log.status, log.results.metrics
```

The status says the run finished cleanly. The metric says the policy
succeeded on every scene, all one of them. `eval` returns a list,
with one log per task, which is why the result is unpacked with
`(log,)`.

## What came back

The log is more than a score. It records each scene's results,
including why each trial ended:

```python
sample = log.samples[0]
sample.scene_id, sample.termination_reasons
```

There is one reason per trial. "success" here came from the
embodiment, which noticed that the dot had reached the cube. The log
also counts the steps taken:

```python
log.stats.total_steps
```

Ten steps, each at most a tenth of a unit, carried the dot from its
corner to the cube. The log was also written to a `logs` folder as JSON,
where it can be read again, re-scored or shared. Chapter 7 opens it
up.

## Real world first

Inspect Robots is designed for real robots first. On a real arm,
nothing tells you for certain whether the cube is in the bowl. A
person may have to put the cube back between trials. Time passes in
seconds, not in steps, and a motor can fault halfway through.

So the basic interfaces assume none of the luxuries of a simulator.
A simulator can offer more, and says so through **capabilities**,
flags on the embodiment that the framework can rely on:

```python
sorted(CubePickEmbodiment().info.capabilities)
```

CubePick can be reset and seeded, it can render a picture, it starts
the next trial on its own, and it has **privileged success**: it knows
the true positions, so it can say exactly when the trial is won. That
last flag is why `success_at_end` works here. On a real robot,
success would come from a person's verdict or a vision model's
judgement instead. Isaac Lab, in Part 2, sits in between: it is a
simulator, so it knows the truth, but you have to tell it what
"success" means.

## If you know Inspect AI

The name is a nod to Inspect AI, an evaluation framework for language
models from the UK AI Security Institute. The shapes match on
purpose, though the projects are separate:

| Inspect AI | Inspect Robots |
|---|---|
| Model | Policy plus embodiment |
| Sample | Scene |
| Task: dataset, solver, scorer | Task: scenes, action manager, scorer |
| `eval()` returns logs | `eval()` returns logs |

The action manager, which plays the part of a solver, is the subject
of chapter 4. If you have never used Inspect AI, you lose nothing:
the book doesn't rely on it.

## Summary

- A robot evaluation has two inputs: a policy, the brain, and an
  embodiment, the body with its world.
- A task says what to test: scenes, a scorer, and a time budget. It
  doesn't say which robot.
- `eval` checks the pair fits, runs a trial per scene, scores it, and
  writes a log.
- Interfaces assume a real robot. Simulators add capabilities, such as
  seeding and privileged success, which the framework can then use.
- CubePick is a toy world that runs anywhere, with no hardware.

## Exercises

1. Why does a robot evaluation need two inputs, when a language model
   evaluation needs one?
2. You have one policy and three robots. Which of the three objects
   (task, policy, embodiment) do you write once, and which three
   times?
3. Why can't `success_at_end` be the scorer on most real robots?
4. CubePick's dot moves at most a tenth of a unit per step. Why did
   the first run take ten steps, and not one?
