# Running Overnight

Set a run going in the evening and read the results over breakfast.
Before you trust a whole night to a policy, try a short rehearsal.
We'll give Statue two tasks and learn to tell from the logs whether
the second one actually ran.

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
recorded, with the name, in every log the benchmark produces.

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
shuts the simulator down. Kit can end the process as it closes. A
second task might never start.

So for several tasks on the same Isaac Lab task, run from Python, with
one embodiment that you build and own. It stays open from the first
task to the last, and the simulator starts once. Here the second task
is the lift with twice the time. Give the benchmark a new version
because the first edition used a different simulator and task.

```python
lift_long = replace(lift, name="nightshift-lift-long",
                    max_seconds=8.0)
night = Benchmark(name="nightshift-isaac", version="2",
                  tasks=[lift, lift_long])
```

```{.python .norun}
with NightshiftFranka() as franka:
    ok, logs = eval_benchmark(night, Statue(), franka,
                              guard=["clamp", "delta-limit"])
    assert ok and len(logs) == 2
    assert [r.stats.total_steps for r in logs] == [1000, 2000]
    assert all(r.results.errored_trials == 0 for r in logs)
```

This is the body of `run_night.py`. Import the policy, task and
bounded arm from the package in chapter 13. Start a fresh process.
In Python the guards are opt-in, as chapter 4 said, so pass them.
On the test machine both tasks finished with the camera on. The
same arm served all ten trials.

Tasks that need a different Isaac Lab task, with another `task_id`,
need a separate process each: one command per task in a shell
script, so each gets a fresh simulator.

`eval_set` and `eval_benchmark` also accept `max_workers`, which runs
tasks side by side in threads. Leave it at one on Isaac Lab. Every
thread would share the process's single simulator. To run in
parallel, use more processes on more GPUs, or more machines.

## Surviving the night

A lost SSH connection can take a run down with it. On the remote
machine, start a `tmux` session with `tmux new -s night`. Inside it,
activate the environment from chapter 9, go to the directory holding
your script, then start the run.

```bash
python run_night.py
```

Press Ctrl-b and then d to detach. In the morning,
`tmux attach -t night` brings you back. A few habits help.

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

Serve the logs folder on the remote machine. Forward the port
printed by the command over SSH to read the report on your laptop.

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

## Reading ten zeroes

The two logs from our rehearsal both gave Statue zero. Taken alone,
that number could mean the policy never lifted a cube, the goal
was unreachable, or the scorer never recognised a lift. To tell
those stories apart, read a little further.

First count the trials. Five in each log, with none lost to errors.
Then look at how they ended. Every trial reached `max_seconds`.
The short task recorded 1,000 steps in all. The long one recorded
2,000. Doubling the time doubled the number of commands the arm
could receive. It made no difference to a policy that kept sending
the same pose.

We repeated the two checks from chapter 12 as short trials, each
with a budget of five steps. With the cube placed at the goal, the
trial ended on the first step and `success_at_end` gave it one.
With the cube below the table, the trial used all five steps and
scored zero. Together those checks tell us more about the zeroes
than another hundred runs of Statue would.

One last check belongs to the pictures. Compare the first frame of
a new trial with the last frame of the previous one. If the cube
has moved in the simulator but the frames agree pixel for pixel,
check the render on reset. A policy can spend its first action
chunk reaching for yesterday's cube.

For a learned policy, keep this little run as a reference. Record
the policy checkpoint, the plugin version and the Isaac Lab task
alongside the seed. Change one thing at a time. If the score jumps
after a simulator upgrade, run Statue and the two controlled checks
again before crediting the policy.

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
- Check trial counts, endings and step totals before interpreting
  a score. Try a known success and a known failure.

## Exercises

1. Why must a benchmark's version change when one task's budget
   changes?
2. A colleague registers the benchmark and runs it with the arm
   given by name. Only the first task writes a log. What might
   have happened, and how would you run it?
3. Two policies are compared on the same benchmark, but one run used
   seed 0 and the other seed 1. Why is the comparison weaker?
4. Both tasks gave Statue zero. What two checks tell you whether
   the scorer can recognise success and failure?
