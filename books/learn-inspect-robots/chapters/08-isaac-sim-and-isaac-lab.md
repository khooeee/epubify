# Isaac Sim and Isaac Lab

CubePick taught the shape of an evaluation, but nothing in it can
slip, fall or collide. To test a real policy before it touches a real
arm, you want a simulator with real physics and real-looking cameras.
NVIDIA's Isaac Sim is one of the most widely used. Isaac Lab is the
framework that turns Isaac Sim scenes into tasks a policy can be
trained and tested on.

This chapter explains the two, and how an Isaac Lab task is put
together, in just enough detail to plug one into Inspect Robots. It
has no code to run; the next chapter sets up the machine.

## Isaac Sim

Isaac Sim is a robot simulator built on NVIDIA's Omniverse platform.
Three things inside it matter here.

- **Scenes are USD files.** USD, Universal Scene Description, is a
  format for 3D worlds that came out of the film industry. A robot, a
  table and a cube are each USD assets, and Isaac Sim loads them into
  one stage, its name for the open scene.
- **Physics runs on the GPU.** Isaac Sim uses NVIDIA's PhysX engine
  to move bodies, joints and contacts. Many copies of a world can be
  simulated at once on one graphics card.
- **Cameras are rendered properly.** Images come from a ray-tracing
  renderer, so a simulated camera produces frames close to what a
  real one would see. That is what makes it useful for testing
  policies that look at pictures.

The price of all this is hardware. Isaac Sim needs an NVIDIA RTX
graphics card, on Linux or Windows. It does not run on a Mac. The
simulator is started inside a Python process as an application
object, and only one can exist in a process at a time.

## Isaac Lab

Isaac Lab is an open-source framework, under the BSD licence, built
on top of Isaac Sim. It was made for robot learning: training
policies by reinforcement learning, learning from demonstrations,
and testing the results. It ships dozens of ready-made tasks, and
each one is registered under a name with Gymnasium, the standard
Python interface for environments that take actions and return
observations.

The task this book uses is `Isaac-Lift-Cube-Franka-v0`. A Franka
Panda, a seven-jointed arm with a two-fingered gripper, stands at a
table. A cube sits in front of it. The goal is to pick the cube up and
carry it to a target point in the air.

## A task is a set of managers

Most Isaac Lab tasks are **manager-based**. The task is a
configuration object, and each part of it is handed to a manager
that does one job:

- The **scene** lists what's in the world: the robot, the table, the
  cube, lights, and any sensors such as cameras.
- **Observations** are grouped. Each group is a list of named terms,
  where a term is a small function that reads one thing from the
  world, such as joint angles or the cube's position. The group
  called `policy` is what a policy sees.
- **Actions** are a list of action terms. Each term owns some of the
  action's numbers and turns them into commands for some joints. The
  Franka lift task has one term for the seven arm joints and one for
  the gripper.
- **Events** happen at set moments. At each reset, one event puts
  everything back to its default pose and another moves the cube to a
  random spot, up to 10 centimetres either way along the table and 25
  across it.
- **Commands** are goals that change over time. In the lift task, a
  command picks a target point for the cube, between 25 and 50
  centimetres above the table.
- **Rewards** score each step, for training.
- **Terminations** decide when an episode ends.

Isaac Lab says **episode** where Inspect Robots says trial. An
episode ends in one of two ways. It **terminates** when something
happened in the world, such as the cube falling off the table. It is
**truncated** when it runs out of time.

The design is good for training. You change a task by changing its
configuration, often in a few lines, without touching the simulator.
Part 2 leans on that: the fixes in chapter 12 are all configuration.

## Steps and time

Physics runs in small steps. The lift task simulates 100 physics
steps per second, but takes an action only every second physics
step. That ratio is called the **decimation**. So the task takes 50
actions per second, and each environment step covers two
hundredths of a second of simulated time. An episode lasts five
seconds, which is 250 steps.

Remember those numbers. Inspect Robots measures budgets in steps, and
turns seconds into steps using the control rate the embodiment
declares. If the declaration and the real rate disagree, the budget
quietly means something else. Chapter 12 shows how.

## Many worlds at once

An Isaac Lab environment holds many copies of its world, side by
side. For training, that might be four thousand Franka arms on one
GPU, each lifting its own cube. Everything comes back batched: the
observation for one term is a tensor whose first dimension counts the
copies. The setting is called `num_envs`.

Evaluation through Inspect Robots uses a single copy, because a trial
is one robot in one world. The plugin asks for `num_envs=1` and peels
the batch dimension off everything it reads.

## The Gymnasium loop

From outside, an Isaac Lab task looks like any Gymnasium
environment. `reset` returns the first observation and an info
dictionary. `step` takes an action and returns five things: the new
observation, a reward, whether it terminated, whether it was
truncated, and an info dictionary. The values are PyTorch tensors that
live on the GPU.

One habit of Isaac Lab matters for evaluation. When a copy of the
world terminates or runs out of time, `step` resets that copy on the
spot, before returning. The observation you get back is the first one
of the next episode. During training that keeps thousands of copies
busy. During evaluation it means the last observation of a trial
shows the start of a new one, so a scorer should never judge by it.

## The app comes first

Isaac Sim must be running before most of Isaac Lab can even be
imported, because Isaac Lab's modules talk to the simulator when they
load. Every Isaac Lab script therefore starts the same way: launch
the app with Isaac Lab's `AppLauncher`, then import the rest. The
plugin does this for you, the first time a trial needs the simulator.

Two launch settings matter. **Headless** mode runs with no window,
which is what you want on a server. **Cameras** are off unless you
enable them, because rendering is expensive; a task that has a camera
sensor fails at startup without it.

## Versions

Isaac Lab releases are tied to Isaac Sim releases, and Isaac Sim
releases are tied to a Python version:

| Isaac Lab | Isaac Sim | Python |
|---|---|---|
| 2.2 | 4.5 or 5.0 | 3.10 or 3.11 |
| 2.3 | 4.5, 5.0 or 5.1 | 3.10 or 3.11 |
| 3.0 | 6.2 | 3.12 |

Isaac Sim 4.x needs Python 3.10, and Inspect Robots 1.0 needs 3.11
or newer, so the useful pairs start at Isaac Sim 5.0. The plugin was
written and tested by its authors on Isaac Sim 5.0 with Isaac Lab
2.2. This book targets the last release of that line: Isaac Lab 2.3.2
on Isaac Sim 5.1, with Python 3.11.

Isaac Lab 3.0 came out in October 2026, with large changes inside and
some renamed tasks. Chapter 14 covers what that means for the plugin.

## Summary

- Isaac Sim simulates physics and renders cameras on an NVIDIA GPU.
  Scenes are USD. Only one simulator app runs per process.
- Isaac Lab builds tasks on Isaac Sim and registers them with
  Gymnasium, under names such as `Isaac-Lift-Cube-Franka-v0`.
- A manager-based task is a configuration: scene, observation
  groups, action terms, events, commands, rewards and terminations.
- The lift task acts 50 times per second, and its episodes last five
  seconds.
- Environments are batched over `num_envs` copies. They reset a copy
  inside `step` when its episode ends.
- The book targets Isaac Lab 2.3.2 on Isaac Sim 5.1 with Python 3.11.

## Exercises

1. Why can't Isaac Sim run on a MacBook?
2. Isaac Lab distinguishes terminated from truncated. Which of the
   two is the cube falling off the table, and which is the five-second
   limit?
3. A task simulates physics 120 times a second with a decimation of
   4. How many actions per second does it take?
4. Why must the observation from the last step of an Isaac Lab
   episode not be used to judge it?
