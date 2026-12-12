# The isaacsim Embodiment

The plugin gives Inspect Robots one new embodiment, registered as
`isaacsim`. It wraps any Isaac Lab task as a body and its world. Out
of the box it is set up for a Franka Panda under joint control, on the
lift task. This chapter reads what it declares, builds a policy that
fits it, and shows how to run the pair, from Python and from the
command line.

## What it declares

You built one in chapter 3, and it is still in the session as `arm`.
Start with its actions:

```python
space = arm.info.action_space
space.shape, space.semantics.control_mode
```

Eight numbers of absolute joint targets: one angle for each of the
Franka's seven joints, then one more for the gripper. The rest of the
semantics says what kind of gripper it is and which frame applies:

```python
space.semantics.gripper, space.semantics.frame
```

A **binary** gripper is either open or shut. The frame is the robot's
base. Two things are missing, and both matter later. There are no
labels naming the eight numbers, and there are no bounds:

```python
space.low, space.high, space.semantics.dim_labels
```

Chapter 4 showed what missing bounds cost: the guards have nothing to
work with. Chapter 13 fills them in.

Now the observations. The embodiment promises one camera and five
state readings, each with a shape and a unit:

```python
for field in arm.info.observation_space.state.fields:
    print(field.key, field.shape, field.unit)
```

Joint angles in radians and speeds in radians per second, for seven
joints. The position of the end effector in metres, its orientation
as a unit quaternion, which is four numbers that describe a rotation,
and the gripper's opening, where 0 means closed and 1 means open.
These names and units are Inspect Robots' standard vocabulary, so a
policy written against them works on any embodiment that uses them.

```python
camera = arm.info.observation_space.cameras[0]
camera.name, camera.height, camera.width
```

The camera is called `base_rgb` and gives square pictures 224
pixels on a side, a size many VLAs were trained on.

Last, the rate and the capabilities:

```python
arm.info.control_hz, sorted(arm.info.capabilities)
```

Thirty commands a second. A simulator can be seeded and reset, it can
render, and it has privileged success: it knows the true state of the
world, so it can say when a task is done. It doesn't claim
`self_paced`, so trials run as fast as the GPU allows.

Keep two of these declarations in mind. The lift task, as chapter 8
said, acts 50 times a second, not 30. And nothing yet guarantees that
the task's own observations match the five readings promised here.
Declarations are promises. The next two chapters check whether the
lift task can keep them.

## Settings

Everything above can be changed when the embodiment is built. The
main settings are:

- `task_id`, the Isaac Lab task to load. The default is
  `Isaac-Lift-Cube-Franka-v0`.
- `num_arm_joints`, the arm's joints, 7 by default. The action has
  this many numbers plus one for the gripper.
- `cameras`, a list of name, height and width for each camera.
- `control_hz`, the declared control rate.
- `headless` and `device`, passed to Isaac Sim's launcher. The device
  defaults to the first GPU, `cuda:0`.
- `obs_group`, `image_keys`, `state_keys` and `success_info_key`,
  which say where in the task's output to find each camera, each
  reading and the success flag. Chapter 11 explains them.

On the command line each setting is an `-E key=value` pair. Values
are parsed as numbers, true or false, or text. That covers
`task_id`, `control_hz` and `headless`, but not the lists and
mappings, such as `cameras` or `state_keys`. Those can only be set
from Python, which is one reason chapter 13 wraps the embodiment in a
plugin of its own.

## A policy that fits

To run anything you need a policy that emits eight joint targets.
Real choices come later in this chapter. First, write the simplest
one possible: **Statue**, which holds the Franka at its home pose
with the gripper open, and never moves.

Isaac Lab's Franka starts at these joint angles, in radians:

```{.python .hide}
from inspect_robots import ActionSemantics, Box, PolicyBase
from inspect_robots import Rubric
```

```python
HOME = np.array([0.0, -0.569, 0.0, -2.810,
                 0.0, 3.037, 0.741])
OPEN = 1.0
```

Statue's action space matches the arm's in every field the check
compares. It requires the joint readings, as a real policy would:

```python
franka_joints = Box(shape=(8,), semantics=ActionSemantics(
    control_mode="joint_pos", gripper="binary", frame="base"))
statue_info = PolicyInfo(
    name="statue", action_space=franka_joints,
    observation_space=ObservationSpace(
        state_keys=frozenset({"joint_pos"})))
```

The policy itself is short, thanks to `PolicyBase`, which supplies
an empty `reset`:

```python
class Statue(PolicyBase):
    info = statue_info
    config = PolicyConfig(action_horizon=10)

    def act(self, obs):
        pose = np.append(HOME, OPEN)
        return ActionChunk([Action(pose)] * 10)
```

Why bother? Because the first run on a new simulator setup should be
a **smoke test**: the cheapest possible policy, used to prove that
reset, step, logging and scoring all work end to end. If Statue
crashes, the problem is the setup, not a model. If Statue scores a
success on a lifting task, the problem is the scoring. A VLA run
costs GPU time and attention; a Statue run costs neither.

## Nightshift learns to lift

Nightshift gets a second task. The scenes are five seeds, each
placing the cube somewhere new. The single rubric says what success
means, in words:

```python
lifted = Rubric("lifted", success_at_end(),
                text="The cube is lifted to the target point.")
lift = Task(
    name="nightshift-lift",
    scenes=[Scene(id=f"cube-{i}", instruction="lift the cube",
                  init_seed=i) for i in range(5)],
    rubrics=[lifted], max_seconds=4.0)
```

The budget is in seconds, so the same task can run anywhere. Now the
check:

```python
check_compatibility(Statue(), arm, task=lift).ok
```

The pair fits. On a GPU machine, the run is one line:

```{.python .norun}
(log,) = eval(lift, Statue(), arm)
```

When the run ends, close the embodiment. An object you built is
yours to close, and an open simulator holds its GPU memory until you
do:

```{.python .norun}
arm.close()
```

## From the command line

The command line needs registered names, so it can't see Statue yet.
For any registered task and policy, though, the run looks like this:

```bash
inspect-robots run --task nightshift-lift \
    --policy statue --embodiment isaacsim \
    -E task_id=Isaac-Lift-Cube-Franka-v0 -E control_hz=50
```

Or set the simulator as the `--sim` stand-in once, in the config
file, with its settings in their own section:

```ini
[defaults]
sim_embodiment = isaacsim

[sim_embodiment.args]
task_id = Isaac-Lift-Cube-Franka-v0
control_hz = 50
headless = true
```

Then `--sim` picks it up for one run:

```bash
inspect-robots run --task nightshift-lift --policy statue --sim
```

When the command line resolves the embodiment by name, it also owns
it, and closes it when the run ends.

## Real policies

Three kinds of policy fit this embodiment as it stands.

- **Your own**, like Statue: any class that emits eight joint
  targets.
- **A served VLA.** The `inspect-robots-xpolicylab` plugin connects
  to a model server that hosts many published VLAs behind one
  protocol, so `--policy xpolicylab -P url=ws://gpu-box:19000` drives
  the arm with whatever model that server runs. The model must have
  been trained to output Franka joint positions.
- **A language model.** The `inspect-robots-agent` plugin turns the
  embodiment's declarations into tools, such as "move these joints to
  these angles", and lets a model such as Claude drive the arm one
  tool call at a time, with `--policy agent`.

Whichever you choose, the check runs first. A VLA trained on a
different arm, or on hand poses instead of joint angles, is turned
away before the simulator even starts.

## Summary

- `isaacsim` declares 8 absolute joint targets with a binary gripper,
  in the base frame, with no bounds or labels.
- It promises a 224-pixel camera called `base_rgb`, and joint, hand
  and gripper readings in standard units.
- It declares 30 commands a second, but the lift task acts 50 times a
  second.
- Simple settings such as `task_id` and `control_hz` work as `-E`
  pairs. Lists and mappings need Python.
- Statue, a policy that never moves, is a cheap smoke test for a new
  setup.
- `sim_embodiment` and `[sim_embodiment.args]` make Isaac Lab the
  `--sim` stand-in.

## Exercises

1. Why does the `isaacsim` action have eight numbers for a
   seven-jointed arm?
2. Statue scored a success on the lift task. What do you suspect,
   and why is that a useful thing to learn early?
3. You pass `-E cameras=wrist_rgb` on the command line. What goes
   wrong?
4. The embodiment's declarations can't prove that the Isaac Lab task
   provides the readings they promise. Why not?
