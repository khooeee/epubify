# The Compatibility Check

A policy trained on one arm sends numbers that mean something on that
arm. Send the same numbers to a different arm and they mean something
else. Seven numbers might be seven joint angles on one robot and a
position, a rotation and a gripper on another. If nobody checks, the
robot simply moves, and you find out from the noise it makes.

Inspect Robots checks before anything moves. This chapter shows what
the policy and the embodiment each declare, and how the check reads
those declarations.

## What an embodiment declares

Every embodiment carries an `info` object. It is a description that
the framework can read without running anything. Start with the
action space, the shape and limits of one action:

```python
world = CubePickEmbodiment()
space = world.info.action_space
space.shape, space.low, space.high
```

An action is two numbers, each between minus and plus a tenth. The
shape says how many numbers; the bounds say how big they may be. Shape
alone is not enough, though. What do the two numbers mean? That is
the job of the **semantics**:

```python
space.semantics
```

Each field answers one question.

- `control_mode` says what the numbers command. Here,
  `eef_delta_pos` means "move the end effector by this much". The end
  effector is the business end of the robot: the hand, gripper or
  tool. Other modes command absolute joint angles (`joint_pos`), joint
  speeds, joint changes, or a full hand pose.
- `rotation_repr` says how a rotation is written, if there is one.
  There are many conventions, and two of them can hold the same four
  numbers in a different order.
- `gripper` says whether there is a gripper and how it is driven:
  `none`, `binary` for open or shut, or `continuous` for anything in
  between.
- `frame` says which way the axes point. `world` is fixed to the room;
  `base` is fixed to the robot's own base.
- `dim_labels` names each number, here `dx` and `dy`.

The observation space lists what the embodiment provides each step:
its cameras, with their sizes, and the names of its state readings.

```python
world.info.observation_space
```

One camera called `top`, and two readings: where the dot is and where
the cube is.

## What a policy declares

A policy carries an `info` object too. Its action space says what it
emits, in the same terms. Its observation space says what it
**requires**: the cameras and readings it can't work without.

```python
scripted = ScriptedPolicy()
scripted.info.action_space.semantics.control_mode
```

```python
scripted.info.observation_space.state_keys
```

The scripted policy emits end-effector moves and needs the two
positions. It doesn't look at the camera at all.

## The check

`check_compatibility` takes the pair and compares the declarations
field by field:

```python
from inspect_robots.compat import check_compatibility
report = check_compatibility(scripted, world)
report.ok, report.issues
```

No issues. Now pair the same policy with a very different body. The
`isaacsim` embodiment wraps a Franka Panda arm in Isaac Lab; Part 2
is all about it. Building one only fills in its `info`. It doesn't
start a simulator, so it works here on a laptop:

```python
from inspect_robots_isaacsim import IsaacSimEmbodiment
arm = IsaacSimEmbodiment()
report = check_compatibility(scripted, arm)
for issue in report.issues:
    print(issue.severity, issue.code)
```

Five issues. Three are errors: the arm wants eight numbers, not two;
it wants joint angles, not hand moves; and it has no reading called
`cube_pos`, which the policy needs. Two are warnings: the arm has a
gripper the policy never commands, and the two use different frames.

## Errors and warnings

An error means the pair can't produce a meaningful trial. Mismatched
shapes, control modes and rotation conventions are errors, and so is
any required camera or reading the embodiment can't supply.

A warning means the pair can run but you should look. A gripper
mismatch is a warning, because a policy might reasonably leave the
gripper alone. So is a frame mismatch, because some policies don't
care which way is up. A difference in control rate is a warning too.
The trial still runs, but the policy is being driven at a speed it
wasn't trained for.

`eval` runs this check first and refuses to start on any error:

```{.python .error}
eval(reach, scripted, arm)
```

The run stops with a `CompatibilityError` that lists every error at
once. Nothing was reset, nothing moved, and no log was written,
because nothing happened worth logging. On a real arm, this is the
cheapest bug you will ever find.

## Same meaning, different name

Sometimes the pair agrees on everything except a name. A policy might
call its camera `front` when the embodiment calls it `top`. Here is
the scripted policy, changed to require a camera by that name:

```{.python .hide}
from dataclasses import replace
from inspect_robots import CameraSpec, ObservationSpace
```

```python
picky = ScriptedPolicy()
needs = ObservationSpace(
    cameras=(CameraSpec("front", 32, 32),),
    state_keys=frozenset({"eef_pos", "cube_pos"}))
picky.info = replace(picky.info, observation_space=needs)
```

The check fails, as it should:

```python
report = check_compatibility(picky, world)
[issue.code for issue in report.issues]
```

You don't need to edit either side. A **remap** tells Inspect Robots
that the policy's name means the embodiment's name:

```python
check_compatibility(picky, world, remap={"front": "top"}).ok
```

`eval` takes the same `remap` argument. It renames the camera in each
observation before the policy sees it, and records the mapping in the
log. Part 2 uses this when a VLA calls its camera one thing and the
simulator calls it another.

## The task is checked too

The check also looks at the task. A task with a `max_seconds` budget
needs an embodiment with a real control rate, or the seconds can't
become steps. A scene that asks for a setup or a target the
embodiment can't build is an error. And a task that scores safety,
which chapter 6 covers, gets a warning if the policy has no way to
refuse.

All of this happens before the first reset. That is the point. When a
check can run without the robot, it should, because the robot is the
slow, expensive and breakable part.

## Summary

- An embodiment's `info` declares its action space, with shape,
  bounds and semantics, and its observation space: cameras and state
  readings.
- A policy's `info` declares the actions it emits and the
  observations it requires.
- Semantics say what the numbers mean: control mode, rotation
  convention, gripper, frame and labels.
- `check_compatibility` compares them. Errors stop `eval` before
  anything moves; warnings are worth reading.
- `remap` aliases a policy's camera or state name to the
  embodiment's.

## Exercises

1. Two arms both take 7-number actions. Why might the check still
   reject a policy trained on one of them for the other?
2. Why is a gripper mismatch only a warning, while a control-mode
   mismatch is an error?
3. Building `IsaacSimEmbodiment()` worked on a laptop with no
   graphics card. Why is that useful?
4. A VLA requires a camera called `wrist_rgb`. Your arm calls it
   `hand_cam`. What do you pass to `eval`?
