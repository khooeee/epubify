# Isaac Sim and Isaac Lab

CubePick taught the shape of an evaluation, but nothing in it can
slip, fall or collide. To test a real policy before it touches a real
arm, you want a simulator with real physics and real-looking cameras.
Imagine the cube sliding off a table. In our setup, Isaac Sim
moves the cube and draws it falling. Isaac Lab decides that the
fall ends the episode. Inspect Robots has to decide what score
to give it. Could a fall ever count as a win?

We'll follow those three decisions through the lift task. The
next chapter sets up the machine.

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

Isaac Lab puts a task around that world. Version 3 can run many
experiments without Isaac Sim, using other physics engines such as
Newton. This book follows one particular route through Lab. Our lift
uses PhysX for movement and, once we add a camera, Isaac Sim's RTX
renderer for pictures. Both run inside the same application, Kit.

Gymnasium gives the world a name and a way to ask it to start over
or take a step. Lab groups its tasks into families. A contributed
task has `IsaacContrib` in its name. The one we want is
`IsaacContrib-Lift-Cube-Franka`.

A Franka Panda, a seven-jointed arm with a two-fingered gripper,
stands at a table. A cube sits in front of it. The goal is to pick
the cube up and carry it to a target point in the air. A training
program might reward an arm for getting closer. Nightshift will
want a yes or no at the end.

## A task is a set of managers

This lift task is **manager-based**. The task is a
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

Here is a strange detail about the lift. The stock task has a
reward for moving the cube towards its goal. Its only early ending
is a drop. A trainer can use a reward at every step. An evaluator
looking for a final verdict has to ask what the ending means.
Chapter 11 follows the consequences of confusing the two.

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

One habit of the lift task matters for evaluation. When a copy
terminates or runs out of time, `step` resets that copy before
returning. The flags describe the episode that just ended. The
state can already describe the next cube. A picture can lag behind
both. Use the reason for ending when you score a trial.

## Who starts the simulator?

In a new Lab 3 program, `launch_simulation` can read a configuration
and start just the parts it needs. A scene with a camera tells the
launcher to start the renderer. Inspect Robots plugin 0.1.1 does
things in a different order. At the first reset it starts Kit with
`AppLauncher`, then asks Lab to build the task. Lab 3 still provides
this launcher for older programs and prints a deprecation warning.

The order matters. A launcher that hasn't seen the task can't know
it will need a picture. We'll ask for rendering explicitly in
chapter 12. A **headless** run simply means no window opens. A
headless robot can still see.

## One set of versions

The examples use Isaac Lab 3.0.0 with Isaac Sim 6.2.0 and Python
3.12. Keep those three together. A task name in an older article
may have disappeared. A change in how the simulator writes a
rotation is harder to spot. The four numbers still fit in the
same space. We'll check what they mean by looking through a camera
whose direction we know.

## Summary

- Isaac Sim simulates physics and renders cameras on an NVIDIA GPU.
  Scenes are USD. Only one simulator app runs per process.
- Isaac Lab builds tasks on Isaac Sim and registers them with
  Gymnasium, under names such as `IsaacContrib-Lift-Cube-Franka`.
- A manager-based task is a configuration: scene, observation
  groups, action terms, events, commands, rewards and terminations.
- The lift task acts 50 times per second, and its episodes last five
  seconds.
- Environments are batched over `num_envs` copies. They reset a copy
  inside `step` when its episode ends.
- The book uses Lab 3.0.0, Sim 6.2.0 and Python 3.12. The plugin
  launches Kit before it loads the task.

## Exercises

1. Why can't Isaac Sim run on a MacBook?
2. Isaac Lab distinguishes terminated from truncated. Which of the
   two is the cube falling off the table, and which is the five-second
   limit?
3. A task simulates physics 120 times a second with a decimation of
   4. How many actions per second does it take?
4. Why must the observation from the last step of an Isaac Lab
   episode not be used to judge it?
