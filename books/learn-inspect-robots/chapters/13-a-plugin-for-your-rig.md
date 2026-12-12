# A Plugin for Your Rig

The fitted task works from Python, but only if you remember three
things: import `nightshift_isaac` first, build the embodiment with the
right name and rate, and pass the guards by hand. The command line
remembers none of them. Worse, the stock embodiment declares no bounds,
so the command line's default guardrails switch themselves off with a
warning.

A plugin fixes all of it. It is an ordinary Python package that tells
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
firmware before you trust them; newer Franka models differ. They are the limits of the joints themselves, and a lab
often sets tighter ones to keep the arm clear of its table and walls.

Bounds tell the clamp guard where the edges are. The delta-limit
guard wants something more: how far each number may move in one step.
Without it, the guard falls back to 5% of the range per step, which
for the first joint is almost 0.3 radians every fiftieth of a second.
That is far faster than the real arm can go. The same documentation
gives the top speed of each joint, about 2.2 radians a second for the first four
and 2.6 for the last three. Divide by the 50 steps a second the task
runs, and round down:

```python
STEP = (0.04,) * 4 + (0.05,) * 3 + (1.0,)
LABELS = tuple(f"joint{i}" for i in range(1, 8)) + ("gripper",)
LIFT_ID = "Nightshift-Lift-Franka-v0"
```

The gripper may jump all the way in one step, because it is either
open or shut. The labels name each number, so logs and the viewer say
`joint4` instead of a position in a list.

## A bounded embodiment

The new embodiment is a small subclass of the plugin's. It sets the
fitted task and true rate as defaults, then rebuilds its declarations
with the bounds, step sizes and labels added. The declarations are
frozen dataclasses, so `replace` makes a changed copy:

```python
class NightshiftFranka(IsaacSimEmbodiment):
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
    lift_cfg.py      the fitted task, from chapter 12
    franka.py        NightshiftFranka and its bounds
    statue.py        the Statue policy
    tasks.py         the nightshift-lift task
```

The `__init__` module holds the `gym.register` call from chapter 12.
Python runs a package's `__init__` before any of its modules, so the
moment Inspect Robots loads `NightshiftFranka`, the fitted task's name
is registered too.

Each factory is something that can be called to make the component.
A class is already one. For the task and the policy, write small
functions that return them, such as `def lift_task(): return lift`.
Then list them in `pyproject.toml`:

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
export ENABLE_CAMERAS=1
inspect-robots run --task nightshift-lift \
    --policy statue --embodiment nightshift-franka
```

The banner names each component and where it came from, and its
guardrails line lists `clamp` and `delta-limit`, with no warning.
Settings passed with `-E` still work, and still reach the
embodiment's constructor: `-E headless=false` opens a window on a
workstation.

To make the fitted simulator the `--sim` stand-in, name it in the
config file:

```bash
inspect-robots config set sim_embodiment nightshift-franka
```

## The same benchmark on a real arm

This is where the design of Part 1 pays off. Suppose your lab has a
real Franka, with an Inspect Robots embodiment of its own from another
plugin, set as the default `embodiment` in the config file. The same
command runs the same task on either:

```bash
inspect-robots run --task nightshift-lift --policy my-vla
inspect-robots run --task nightshift-lift --policy my-vla --sim
```

The first moves the real arm. The second runs Isaac Lab. Both runs
are checked for compatibility against the same declarations, both
are guarded by the same bounds and step limits, and both write logs
that can be read side by side. For that to hold, the simulated
embodiment must declare what the real one does: the same action
meaning, the same readings, the same camera names, the same rate. A
plugin like this one is where you write that agreement down.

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
