# Running Overnight, and Isaac Lab 3

The name nightshift was a promise: set the run going in the evening,
read the results in the morning. This last chapter makes good on it.
It bundles tasks into a versioned benchmark, runs one through the
night on a GPU machine without losing it to a dropped connection, and
reads it back over breakfast. Then it looks ahead to Isaac Lab 3,
which changes enough to break the code of chapter 12 in quiet ways.

## A benchmark

A **benchmark** is a named, versioned list of tasks. It's what you
publish, and what you compare across policies and months. Build a
toy one from Part 1's tasks, giving the tighter task a name of its
own, because a benchmark refuses two tasks with the same name:

```{.python .hide}
from inspect_robots import Benchmark, eval_benchmark
```

```python
toy = Benchmark(
    name="nightshift-toy", version="1",
    tasks=[nightshift, replace(tight, name="nightshift-tight")])
toy.task_names
```

The version is a promise to the reader of your results. Change a
scene, a rubric or a budget, and bump it, so that numbers from
different versions are never averaged together. The version is
recorded, with the name, in every log the benchmark produces:

`eval_benchmark` runs every task, one after the other, and returns
whether they all finished, along with one log per task:

```python
ok, logs = eval_benchmark(toy, "scripted", "cubepick",
                          log_dir="bench")
ok, [log.results.metrics for log in logs]
```

```python
logs[0].eval.benchmark
```

A task that fails outright, say because the policy doesn't fit,
becomes an error log, and the rest still run. Only a safety stop or
an interrupt from the keyboard halts the whole set.

The command line runs a registered benchmark by name, with
`--benchmark`, and a plugin registers one through the
`inspect_robots.benchmarks` entry-point group. Its factory returns
the `Benchmark`.

## One process, one simulator

On Isaac Lab, a benchmark meets the rule from chapter 11: one
simulator per process. When the embodiment is given by name, the run
builds a fresh one for each task and closes it at the end, which
shuts the simulator down. The plugin's own notes call Isaac Sim a
hard process singleton. Don't count on starting it twice in one
process, even after a clean close.

So for several tasks on the same Isaac Lab task, run from Python, with
one embodiment that you build and own. It stays open from the first
task to the last, and the simulator starts once. Here the second task
is the lift with twice the time:

```python
lift_long = replace(lift, name="nightshift-lift-long",
                    max_seconds=8.0)
night = Benchmark(name="nightshift-isaac", version="1",
                  tasks=[lift, lift_long])
```

```{.python .norun}
with NightshiftFranka() as franka:
    ok, logs = eval_benchmark(night, my_vla, franka,
                              guard=["clamp", "delta-limit"])
```

From Python the guards are opt-in, as chapter 4 said, so pass them.
Tasks that need a different Isaac Lab task, with another `task_id`,
need a separate process each: one command per task in a shell
script, so each gets a fresh simulator.

`eval_set` and `eval_benchmark` also accept `max_workers`, which runs
tasks side by side in threads. Leave it at one on Isaac Lab. Every
thread would share the process's single simulator. To run in
parallel, use more processes on more GPUs, or more machines.

## Surviving the night

A run started over SSH dies when the connection drops, unless it
runs inside something that outlives the connection. `tmux` is the
usual choice: start a session, start the run inside it, detach, and
log out. Reattach in the morning to see how it ended.

```bash
tmux new -s night
python run_night.py   # then Ctrl-b d to detach
```

A few habits make the morning easier.

- **Decide what an error budget is.** Errored trials, where the
  policy crashed or broke a rule, are left out of the metrics and
  counted separately. A policy server that falls over at midnight
  would leave a night of errors. `--fail-on-error`, or
  `fail_on_error` in Python, stops the run after the first error, a
  count, or a proportion.
- **Keep the seed.** The run seed is 0 unless you change it, and it
  decides every cube's starting place. Two policies run with the same
  seed meet the same cubes.
- **Store frames only if someone will watch them.** Camera frames
  for every step of a night's run take a lot of disk. Turn on
  `--store-frames` for the runs you'll review, or keep the Rerun
  recordings instead.
- **Know that a crashed run starts over.** Version 1.0.0 doesn't yet
  resume a half-finished run. It accepts a `retry_attempts` setting
  but doesn't act on it. Every finished task's log is safe on disk,
  so rerun only the tasks that didn't finish.

## The morning

Serve the logs folder and open it from your laptop, over the SSH
tunnel from chapter 9:

```bash
inspect-robots view logs/ --serve
```

The index lists every run, newest first. Open one, and each scene
shows its rubrics, its verdicts, how it ended, and its frames if
they were kept. If a verdict looks wrong, don't edit the log. Add an
annotation with `inspect-robots edit`, give your reason, and let
`inspect-robots score` recompute the results, as chapter 7 showed.

Then ask the question every night's run is for: is this policy ready
for the real arm? The answer belongs in the log too, as the reason
for the next run.

## Isaac Lab 3

Isaac Lab 3.0 came out in October 2026, on Isaac Sim 6.2 and Python
3.12. The notes below come from reading its 3.0.0 source. Nothing in
them was run for this book, and the plugin was written for the 2.x
line, so test before you trust.

**A new environment.** Python 3.12 means a fresh environment, built
the way chapter 9 did with the newer versions. Inspect Robots 1.0
and the plugin both allow 3.12.

**Tasks moved.** Isaac Lab 3 reorganized its tasks into families.
The `manager_based` package is gone, and the single-cube Franka lift
task now lives under a family of contributed tasks, registered as
`IsaacContrib-Lift-Cube-Franka`. The plugin's default task name no
longer exists, so every run must name its task. Nightshift's plugin
already does. Its imports change, and the goal test now lives with
the core lifting tasks:

```{.python .norun}
from isaaclab_tasks.contrib.lift import mdp
from isaaclab_tasks.contrib.lift.config \
    .franka import joint_pos_env_cfg as stock
from isaaclab_tasks.core.lift.mdp import object_reached_goal
```

**Quaternions turned around.** This is the dangerous one. Isaac Lab
2 wrote quaternions with `w` first. Isaac Lab 3 writes `w` last. The
camera's rotation in chapter 12 must be rewritten as
`(0.0, 0.7071, 0.0, 0.7071)`, or the camera will look the wrong way.
And the `eef_quat` reading changes order, while keeping its name,
shape and unit. No compatibility check can catch that: a policy that
reads `eef_quat` the old way will get numbers that look fine and mean
something else. Either reorder the reading in your observation
function, so the embodiment keeps one convention across versions, or
write the convention into the embodiment's documentation and check
every policy against it.

**Arrays have a new wrapper.** Readings inside Isaac Lab are now
stored as Warp arrays, NVIDIA's own GPU arrays, behind a wrapper with
a `.torch` view. Observation functions you write should return that
view, such as `robot.data.joint_pos.torch`, so they hand PyTorch
tensors to the manager as before.

**A new launcher.** `AppLauncher`, which the plugin uses, still works
but is deprecated, and logs a warning, in favour of a function that
starts only the parts of the simulator a configuration needs. It also
turns on camera rendering by itself when the scene has cameras.

None of this changes Inspect Robots' side. The task, the policy, the
rubrics and the logs are the same. That is the point of keeping
simulator details inside the embodiment and its task: when the
simulator changes, the benchmark doesn't.

## Summary

- A benchmark is a named, versioned list of tasks. Bump the version
  whenever any task changes.
- `eval_benchmark` runs each task in turn, with an error log for any
  task that fails.
- On Isaac Lab, keep one embodiment open across tasks from Python,
  and use a separate process per Isaac Lab task. Leave `max_workers`
  at one.
- Run inside `tmux`, set an error budget, keep the seed, and store
  frames only when they'll be watched.
- Version 1.0.0 doesn't resume a crashed run. Rerun the unfinished
  tasks.
- Isaac Lab 3 needs Python 3.12, renames and moves the lift task,
  puts the quaternion's `w` last, and wraps arrays for Warp.

## Exercises

1. Why must a benchmark's version change when one task's budget
   changes?
2. You run `inspect-robots run --benchmark nightshift-isaac` with two
   tasks, and the second task fails as the simulator starts. What is
   the likely cause, and what is the fix?
3. Two policies are compared on the same benchmark, but one run used
   seed 0 and the other seed 1. Why is the comparison weaker?
4. Why is the change to quaternion order more dangerous than the
   renamed task?
