# Preface {.unnumbered}

A robot policy is the program that decides how a robot moves. Today
it is often a large neural network that looks at camera images,
reads an instruction such as "put the cube in the bowl", and answers
with motor commands. To know whether a policy is any good, you have
to run it many times, on many starting layouts, and keep honest
score.

Inspect Robots is an open-source framework for exactly that. You
describe what to test once. Then you run any policy against any
robot or simulator that fits, and you get a log that says what
happened, how it was scored, and how to repeat it.

This book teaches Inspect Robots from a first run to a benchmark of
your own, and then shows how to point it at Isaac Lab, NVIDIA's
robot-learning framework built on the Isaac Sim simulator. The prose
carries every idea. The code is short and shows the idea; you never
need to type it in.

## Who this book is for {.unnumbered}

You can read a little Python. You have seen a robot arm, even if only
in a video, and you know that it has joints and a gripper. You do not
need to know anything about robot learning, simulation or
evaluation. Each new word is explained when it first appears.

## The running example {.unnumbered}

The book builds one thing: **nightshift**, a small benchmark meant to
run while you sleep. A benchmark is a fixed set of tests with a name
and a version, so two people who run it get numbers they can compare.

In the first part, nightshift lives in a toy world that ships with
Inspect Robots: a dot on a square table that has to reach a cube. You
give it scenes and scores, write a policy of your own that gets tired
and gives up, and read the logs it leaves behind. In the second part,
nightshift moves to a simulated Franka Panda arm in Isaac Lab, which
has to lift a real-looking cube off a real-looking table. Most of the
benchmark carries over unchanged. Where it doesn't, you will see
exactly why.

## How the book is organised {.unnumbered}

1. **Inspect Robots on a toy table** (chapters 1–7): the two inputs
   to every robot evaluation, scenes and tasks, the compatibility
   check, the control loop and its safety guards, writing a policy,
   scoring, and logs.
2. **Isaac Lab** (chapters 8–14): what Isaac Sim and Isaac Lab are,
   setting them up, the `isaacsim` embodiment and how it works inside,
   fitting an Isaac Lab task to it, packaging your setup as a plugin,
   running the benchmark overnight, and what changes in Isaac Lab 3.

Each chapter ends with a summary and a few questions to think about.
None of them need a computer. Answers are in Appendix B. Appendix A
is a cheat sheet.

## How to read the code {.unnumbered}

Examples are Python. They run in order, in one session, so later
examples can use names made by earlier ones. Output follows the code:

```python
print("Hello, robot")
```

When the last line of an example is a value, the book shows that
value, the way the Python prompt does:

```python
2 + 2
```

Some setup, such as imports, runs out of sight so the pages stay
short.

## Versions {.unnumbered}

Every runnable example was tested in December 2026 on a Mac, with
Python 3.11, Inspect Robots 1.0.0, its Isaac Lab plugin
`inspect-robots-isaacsim` 0.1.1, NumPy 1.26.4 and Gymnasium 1.2.1.
The output you see is the real output, captured when the book was
built.

Isaac Sim needs an NVIDIA graphics card, so it can't run on a Mac.
The Isaac Lab code in Part 2 targets Isaac Lab 2.3.2 with Isaac Sim
5.1. It was checked line by line against the Isaac Lab source, but not
run. Those examples show code with no output, and the text says so.
Everything on the Inspect Robots side of Part 2 does run, because the
plugin can be built, inspected and checked without a simulator.

Inspect Robots is young and moves quickly. The ideas in this book,
two inputs, a check before anything moves, and a log you can trust,
are its foundations and change slowly. Flags and defaults change more
often. When a detail matters, check `inspect-robots --help` and the
guides in the project's repository.
