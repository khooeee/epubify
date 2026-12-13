# A Plugin for Your Rig

To run the fitted task from Python we had to import
`nightshift_isaac` and build a camera arm with the right task name
and rate. The command line still knows nothing about that arm.
And the stock embodiment declares no bounds, so the command line
turns off its usual guards with a warning.

A plugin can solve both problems. It is an ordinary Python package that tells
Inspect Robots, through its package metadata, which components it
provides. Once installed, its names work everywhere: in `eval`, in
`inspect-robots run`, and in the config file. This chapter turns
`nightshift_isaac` into one.

## Bounds from the maker

Start with what the stock embodiment left out. A Franka Panda's
joints have published limits, in radians. Franka lists them in the
documentation for its research control interface, and your
embodiment should declare them too:

```python
LOW = np.array([-2.8973, -1.7628, -2.8973, -3.0718,
                -2.8973, -0.0175, -2.8973, 0.0])
HIGH = np.array([2.8973, 1.7628, 2.8973, -0.0698,
                 2.8973, 3.7525, 2.8973, 1.0])
```

The last number in each is the gripper, from 0 for closed to 1 for
open. Check these against the documentation for your own arm and its
firmware before you trust them. Other Franka models differ. These
limits describe individual joints. They can't tell you whether the
hand is about to hit the table.

Bounds tell the clamp guard where the edges are. The delta-limit
guard wants something more: how far each number may move in one step.
Without it, the guard falls back to 5% of the range per step, which
for the first joint is almost 0.3 radians every fiftieth of a second.
That is far faster than the real arm can go. The same documentation
gives the top speed of each joint, about 2.2 radians a second for
the first four and 2.6 for the last three. Divide by the 50 steps
a second the task runs, and round down.

```python
STEP = (0.04,) * 4 + (0.05,) * 3 + (1.0,)
LABELS = tuple(f"joint{i}" for i in range(1, 8)) + ("gripper",)
LIFT_ID = "Nightshift-Lift-Franka-v0"
```

The gripper may jump all the way in one step, because it is either
open or shut. The labels name each number, so logs and the viewer say
`joint4` instead of a position in a list.

## A bounded embodiment

Keep the camera launch from chapter 12. A subclass of `CameraArm`
sets the fitted task and true rate as defaults, then rebuilds its
declarations with the bounds, step sizes and labels added. The
declarations are frozen dataclasses, so `replace` makes a copy
with the changes.

```python
class NightshiftFranka(CameraArm):
    def __init__(self, **settings):
        settings.setdefault("task_id", LIFT_ID)
        settings.setdefault("control_hz", 50.0)
        super().__init__(name="nightshift-franka", **settings)
        self.info = replace(self.info, action_space=bounded(
            self.info.action_space))
```

The helper that adds the bounds:

```python
def bounded(space):
    sem = replace(space.semantics, dim_labels=LABELS,
                  max_step=STEP)
    return replace(space, low=LOW, high=HIGH, semantics=sem)
```

Build one. Like its parent, it starts nothing:

```python
franka = NightshiftFranka()
franka.info.name, franka.task_id, franka.info.control_hz
```

## Guards that work

Chapter 4 couldn't build a delta-limit guard for the stock embodiment.
For this one, both guards build, with no settings:

```python
space = franka.info.action_space
guard = build_guard(["clamp", "delta-limit"], space)
```

To see them at work, review two actions by hand, the way the control
loop does. The first is Statue's home pose. The second leaps a whole
radian on every joint and closes the gripper:

```python
store = {}
home = guard.review(Action(np.append(HOME, OPEN)), store)
leap = guard.review(Action(np.append(HOME + 1, 0.0)), store)
np.round(leap.data - home.data, 3)
```

Each joint moved only its allowed step, and the gripper closed at once.
The sixth joint shows both guards in turn: a whole radian would have
taken it past its upper limit, so the clamp cut it to the bound, and
then the delta limit cut it to a twentieth of a radian. The `store`
is where the guard keeps the last approved action between reviews.

The command line now builds the same pair by default, for every run on
this embodiment, without a flag. An embodiment can also add guards of
its own to that default chain, through a method named
`contribute_guards`, for checks only it can make.

The check still passes for Statue:

```python
check_compatibility(Statue(), franka, task=lift).ok
```

## Registering the names

Chapter 5 registered Sleepy with a decorator, which works only in the
process that ran it. A plugin registers its names through **entry
points**: lines in the package's metadata that point at factories.
Inspect Robots reads them when it starts, without importing anything
until a name is used.

The package now has a few modules, each with one job:

```text
nightshift-isaac/
  pyproject.toml
  nightshift_isaac/
    __init__.py      registers the gym name
    lift_cfg.py      the fitted task
    franka.py        CameraArm and NightshiftFranka
    statue.py        the Statue policy
    tasks.py         the nightshift-lift task
```

The `__init__` module holds the `gym.register` call from chapter 12.
Python runs a package's `__init__` before any of its modules, so the
moment Inspect Robots loads `NightshiftFranka`, the fitted task's name
is registered too.

Each factory is something that can be called to make the component.
The policy and arm classes already do that. For the task, add
`def lift_task(): return lift` to `tasks.py`.

Start `pyproject.toml` with the package name and version.

```toml
[project]
name = "nightshift-isaac"
version = "0.1.0"
```

Below that, register all three names. The policy class serves as
its own factory.

```toml
[project.entry-points."inspect_robots.embodiments"]
nightshift-franka = "nightshift_isaac.franka:NightshiftFranka"

[project.entry-points."inspect_robots.tasks"]
nightshift-lift = "nightshift_isaac.tasks:lift_task"

[project.entry-points."inspect_robots.policies"]
statue = "nightshift_isaac.statue:Statue"
```

Each group is a kind of component, and each line is a name and the
factory that makes it, written as module, colon, attribute. Install
the package into the Isaac environment, in editable mode so changes
take effect without reinstalling:

```bash
uv pip install -e nightshift-isaac
inspect-robots list embodiments
```

The list now shows `nightshift-franka` beside `cubepick` and
`isaacsim`.

## One line to run it

Everything the run needs is now behind three names:

```bash
inspect-robots run --task nightshift-lift \
    --policy statue --embodiment nightshift-franka
```

In our run the banner named Statue and `nightshift-franka`. Both
`clamp` and `delta-limit` were active. The command line built the
arm, so it also closed it. Check the JSON log on disk after Kit
shuts down. The process can exit before the usual summary prints.

Clear any stock `[sim_embodiment.args]` settings from chapter 10
before switching. Then name the fitted simulator in the config file.

```bash
inspect-robots config set sim_embodiment nightshift-franka
```

## The simulator switch

Suppose the defaults in chapter 7 still select CubePick. The
`--sim` switch should now give Statue the fitted arm. Try it with
the same task and policy, leaving out the embodiment name.

```bash
inspect-robots run --task nightshift-lift --policy statue --sim
```

Why clear the old settings? An explicit `task_id` there overrides
the default our constructor just set. The name in the banner could
be right while the world behind it is wrong.

A physical robot could have an embodiment of its own. Before
comparing its log with the simulation, check the meaning and order
of the joints, the hand's coordinate frame, the camera names and
the rate. The simulated limits only check numbers in this example.
They say nothing about a clear path through a real room.

## Summary

- A plugin is a package whose metadata lists entry points: a name and
  a factory for each component.
- Entry points make names work from `eval`, the command line and the
  config file, in any process.
- Add the arm's joint limits as bounds, and per-step limits from its
  top speeds, so both default guards can work.
- `replace` makes a changed copy of frozen declarations.
- Registering the gym name in the package's `__init__` means it is
  ready whenever the embodiment is loaded.
- A simulated embodiment that matches the real one lets `--sim` swap
  them without changing anything else.

## Exercises

1. Why do the bounds alone not make the delta-limit guard useful for
   a Franka?
2. Why is the gripper's step limit 1.0, when the joints' are 0.04 or
   0.05?
3. A colleague registers `nightshift-franka` with the `@embodiment`
   decorator in a script. Why can't `inspect-robots run` find it?
4. A real arm's adapter declares a camera named `front`, and the
   simulated one `base_rgb`. What goes wrong when a policy is run
   with `--sim`?
