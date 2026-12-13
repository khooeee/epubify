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

## Versions {.unnumbered}

We tested the examples in December 2026 on Ubuntu 24.04.5 LTS.
Both test environments used Python 3.12.13, Inspect Robots 1.0.0,
`inspect-robots-isaacsim` 0.1.1, NumPy 2.5.1 and Gymnasium 1.3.0.

- **Short Python examples.** The book build runs these without a
  simulator and captures the output you see on the page.
- **Simulation examples in chapters 9–14.** We ran these separately
  with Isaac Lab 3.0.0, Isaac Sim 6.2.0, PyTorch 2.11.0 with CUDA
  13.0 and Warp 1.17.0. We used an NVIDIA GeForce RTX 5090 Laptop
  GPU with driver 595.104.02.

If you check the versions yourself, look for the `v3.0.0` tag on
the Isaac Lab repository. Its `isaaclab` Python package has its own
version number, 28.0.0. Chapter 9 shows how to install that release.

We tested the simulated arm and camera with the book's Statue
policy. We didn't test a physical arm, an external model server
or the optional Rerun viewer.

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
   and checking the results of an overnight run.

Each chapter ends with a summary and a few questions to think about.
None of them need a computer. Answers are in Appendix B. Appendix A
is a cheat sheet.

## How to read the code {.unnumbered}

The short Python examples share a session. Later examples can use
names made by earlier ones. Output follows the code.

```python
print("Hello, robot")
```

When the last line of an example is a value, the book shows that
value, the way the Python prompt does:

```python
2 + 2
```

Some setup, such as imports, runs out of sight so the pages stay
short. Each simulator launch gets a fresh Python process. A small
package lets those examples share definitions from earlier pages.
The text describes what we saw, from the first reset to the last
score.

Inspect Robots is young and moves quickly. The ideas in this book,
two inputs, a check before anything moves, and a log you can trust,
are its foundations and change slowly. Flags and defaults change more
often. When a detail matters, check `inspect-robots --help` and the
guides in the project's repository.
