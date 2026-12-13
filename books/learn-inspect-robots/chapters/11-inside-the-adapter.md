# Inside the Adapter

The `isaacsim` embodiment is an adapter: a few hundred lines that
stand between Inspect Robots' types and Isaac Lab's. Knowing what
those lines do is the difference between trusting a result and hoping
for one. This chapter follows a trial through the adapter, from the
first reset to the last step, and peeks at the parts that translate
one world into the other.

The peeks call methods whose names start with an underscore. In
Python that means private: they can change in any release, and a
program that relies on them needs a version pin. Chapter 12 uses
one such method to start the renderer. The methods below only
move arrays around, so we can try them without Isaac.

## Nothing happens until it must

Building the embodiment imports nothing heavy. PyTorch, Isaac Sim and
Isaac Lab are imported inside the methods that need them, the first
time they're needed. That is why chapter 9 could build one on a
laptop, and why `inspect-robots list` doesn't take a minute to start.

On the stock arm, the first `reset` launches the simulator and
builds the task. It imports PyTorch, then starts Isaac Sim through Isaac
Lab's launcher, with the `headless` and `device` settings you gave.
The rest happens in five steps.

1. It imports Isaac Lab's task package, which registers every
   task family with Gymnasium, including the contributed lift.
2. It asks Isaac Lab for the configuration registered under
   `task_id`, with one copy of the world and your device.
3. When headless, it turns off every `debug_vis` switch in that
   configuration. Debug markers, such as the floating arrow that
   shows the lift task's goal, exist for a person watching a window.
   Building them loads shader machinery, and the plugin's authors saw
   environment creation hang forever on a machine with a broken
   graphics library. With no window, the safe choice is never to
   build them.
4. It asks the `policy` observation group to keep its terms separate.
   By default Isaac Lab glues all the terms of a group into one long
   tensor, which loses the names. The adapter maps readings by name,
   so it needs them kept apart.
5. It creates the environment with `gym.make`, passing that adjusted
   configuration.

Later resets skip all of this. The environment is kept, and `reset`
just calls the environment's own reset with the trial's seed. That
seed is the one from chapter 2, mixed from the run, the scene and the
epoch. The lift task uses it to place the cube.

## One simulator per process

Use one running Kit application per process. Starting a second
one can crash the process. The stock adapter keeps the running
application in a module-level variable. A second stock embodiment
in the same process reuses it.

The same rule shapes how you should run more than one task. Two tasks
can share a process, one after the other, with the same simulator.
Use one live arm for both. The camera subclass in chapter 12 owns
its own app and must be the only arm in its process.

## Each step

`step` receives an Inspect Robots action: a NumPy array of eight
numbers. It turns them into a PyTorch tensor of 32-bit floats on the
simulator's device, with shape one by eight, because the environment
expects a batch with one row per copy of the world. Then it calls the
environment's `step`, and translates the five things that come back.

The reward and the two flags, terminated and truncated, are read as
plain numbers from the one copy. The observation goes through the
translation described next. And the adapter decides whether the step
was a success. If the episode terminated and that decision says yes,
the step's termination reason is `success`, which is what
`success_at_end` looks for. A termination that isn't a success has no
reason at all. That decision is the part to watch most closely.

## Translating observations

Isaac Lab returns observations as a dictionary of groups. The adapter
takes the group named by `obs_group`, normally `policy`. Then, for
each camera and each state reading the embodiment declared, it looks
for a key with the same name in that group. `image_keys` and
`state_keys` can map a declared name to a different key. Anything it
can't find is left out, silently.

Here is a dictionary shaped like what the stock lift task returns,
with zeros where the real values would be:

```python
group = {
    "joint_pos": np.zeros((1, 9)),
    "joint_vel": np.zeros((1, 9)),
    "object_position": np.array([[0.5, 0.0, 0.055]]),
    "target_object_position": np.zeros((1, 7)),
    "actions": np.zeros((1, 8)),
}
```

Pass it through the adapter's translation:

```python
obs = arm._to_observation({"policy": group}, "lift the cube")
sorted(obs.state), obs.state["joint_pos"].shape, obs.images
```

Look closely. Of the five readings the embodiment promised, only two
arrived, because only two names matched. The joint readings have nine
numbers each, not seven: the lift task reports the two finger joints
too. There is no camera picture, because the task has no camera. The
hand position, orientation and gripper are missing. And the cube's
position, which is in the task's output, was dropped, because the
embodiment never declared it.

None of that raised an error. A policy that needs `eef_pos` would
fail at its first step with a `PolicyError`. A policy that reads
`joint_pos` and expects seven numbers might do something stranger.
Chapter 12 fixes the task so every promise is kept.

## Pictures

Camera tensors need more work. The adapter drops the batch dimension
and, if the colour channels come first, moves them last, which is the
layout Inspect Robots uses. Then it makes sure the picture is in
bytes, 0 to 255. A tiny two-by-two picture in floating point, with
every value at one half, comes out grey:

```python
tiny = np.full((1, 3, 2, 2), 0.5, dtype=np.float32)
pic = arm._to_observation({"policy": {"base_rgb": tiny}}, None)
image = pic.images["base_rgb"]
image.shape, image.dtype, image[0, 0]
```

That rule assumes floats run from 0 to 1. Isaac Lab's image term can
also normalize a picture by subtracting its average brightness, which
leaves values around zero, many of them negative. Those become black:

```python
dim = np.full((1, 2, 2, 3), -0.1, dtype=np.float32)
pic = arm._to_observation({"policy": {"base_rgb": dim}}, None)
pic.images["base_rgb"][0, 0]
```

So a camera term for evaluation should hand over raw pictures. The
next chapter's camera does.

## Deciding success

After each step, the adapter decides whether the trial succeeded. If
the task's info dictionary has a key named by `success_info_key`,
which is `success` by default, its value is the answer. Isaac Lab's
manager-based tasks don't add such a key. Their info dictionary holds
only logging data.

What then? Version 0.1.1 of the plugin, the one on PyPI, falls back to
the terminated flag: if the episode terminated, it counts as success.

```python
arm._read_success({"log": {}}, np.array([True]))
```

Now recall the lift task's terminations from chapter 8. Running out
of time is truncation, not termination. The one thing that
terminates an episode is the cube dropping off the table. So with the
stock task and this plugin version, the only way a trial is marked a
success is by knocking the cube onto the floor.

We tested both endings in Lab 3. In one trial we put the cube below
the table. That step reported success, and the cube was already
back on the table when we read its position. In another trial we
let the simulator reach its own 250-step limit. The step reported
a truncation with no success.

Statue's ordinary four-second run ended after 200 steps. It never
reached either of those endings, so the mistake stayed hidden.
That's why the next chapter tests a known failure and a known
success as well as running Statue.

## Holding nothing

A long evaluation must not slowly fill up memory. The adapter keeps
no per-step data on itself. It copies each observation out of Isaac
Lab's buffers into fresh NumPy arrays, because Isaac reuses those
buffers on the next step. The plugin's tests check that memory stays
flat over thousands of steps.

Two habits keep a whole run tidy. Close what you build: an embodiment
you construct is yours to close, and the cleanest way is a `with`
block, which closes it however the block ends. And if your scorers
don't need pictures, leave the sensor and its observation term out
of the task. Removing a name from the adapter alone only stops it
copying the picture.

## Summary

- The adapter imports Isaac lazily. The first reset launches the
  simulator and builds the task; later resets reuse both.
- Headless runs switch off debug markers, and the observation group
  is asked to keep its terms separate, so readings keep their names.
- Keep one Isaac Sim app per process. The stock adapter caches it.
  The camera subclass in chapter 12 needs a process of its own.
- Observations are matched by name. Anything missing is dropped
  without an error.
- Float pictures are assumed to run from 0 to 1. Normalized images
  come out black.
- Plugin 0.1.1 treats any termination as success when the task gives
  no success key. On the stock lift task, that rewards dropping the
  cube.

## Exercises

1. Why can't the stock plugin decide whether to enable rendering
   by looking for a camera in the task configuration at launch?
2. What goes wrong if the observation group keeps its default of
   joining all terms into one tensor?
3. A policy requires `eef_pos`. The compatibility check passed. Why
   might it still fail at the first step?
4. Why might a flailing policy beat a still one on the stock
   lift task under plugin 0.1.1?
