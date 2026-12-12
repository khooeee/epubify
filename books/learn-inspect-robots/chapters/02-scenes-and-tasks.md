# Scenes and Tasks

One trial proves very little. The dot reached the cube once, from one
starting layout. A policy that only works when the cube sits in one
spot is not much of a policy. This chapter turns nightshift into a
real test: several layouts, a time budget, and repeated tries, all
reproducible down to the last step.

## A scene is a starting point

A **scene** is one starting condition. It has three main parts:

- an `id`, unique within the task, so results can be traced back;
- an `instruction`, the words handed to the policy;
- an `init_seed`, a number that picks the layout.

The seed is how a simulator turns one scene into one exact
arrangement of the world. CubePick uses it to place the cube. You can
see that by resetting the embodiment by hand, which is all `eval`
does at the start of each trial:

```{.python .hide}
from inspect_robots import Epochs
from inspect_robots.mock import RandomPolicy
```

```python
world = CubePickEmbodiment()
scene = Scene(id="a", instruction="reach the cube")
for seed in [1, 2, 1]:
    obs = world.reset(scene, seed=seed)
    print(seed, obs.state["cube_pos"].round(2))
```

The same seed gives the same cube, every time and on every machine.
A different seed moves it. The reset also returns the first
observation, so the policy has something to look at before its first
move.

A scene can carry more. A `target` describes what success means, for
scorers that need it, and `metadata` holds anything else you want in
the log. Nightshift doesn't need either yet.

## Five layouts

Here is nightshift with five scenes, one per seed:

```python
scenes = [
    Scene(id=f"layout-{i}", instruction="reach the cube",
          init_seed=i)
    for i in range(5)
]
```

The task keeps the same scorer and budget as before:

```python
reach = Task(name="nightshift-reach", scenes=scenes,
             scorer=success_at_end(), max_steps=50)
(log,) = eval(reach, ScriptedPolicy(), CubePickEmbodiment())
log.results.metrics, log.stats.total_steps
```

The scripted policy wins all five, in 45 steps between them. The
metric is the mean over scenes, so 1.0 means five out of five.

## Where seeds come from

The seed a trial actually uses is not the scene's `init_seed` alone.
Inspect Robots mixes three numbers: the seed of the whole run, which
`eval` takes as `seed` and which defaults to 0; the scene's
`init_seed`; and the epoch, which is the repeat number, coming up
shortly. The mix is a fixed hash, so the same three numbers always
give the same trial seed.

That gives you two useful properties. Change the run seed and every
layout changes together, so you can draw a fresh sample of the world
without editing scenes. Keep it, and a run repeats exactly.

If you pass `seed=None`, Inspect Robots draws a random run seed and
writes it into the log. The run is still reproducible afterwards,
because the seed is on record. An "unseeded" run is never the same as
`seed=0`.

## A baseline that fails

A good test has a floor. Before trusting a high score, check that a
policy with no idea what it's doing scores low. Inspect Robots ships
one, a policy that makes random small moves:

```python
(log,) = eval(reach, RandomPolicy(seed=0), CubePickEmbodiment())
log.results.metrics
```

Zero. It wanders until the budget runs out. If a random policy had
scored well, the task would be too easy to tell policies apart, and
any number from it would be noise.

## The budget

Every task declares exactly one horizon, its limit on how long a
trial may run. `max_steps` counts control steps. `max_seconds` counts
time instead, and Inspect Robots turns it into steps using the
embodiment's control rate, the number of commands it takes per
second. CubePick runs at 10 per second, so half a second is five
steps:

```python
quick = Task(name="nightshift-reach", scenes=scenes,
             scorer=success_at_end(), max_seconds=0.5)
(log,) = eval(quick, ScriptedPolicy(), CubePickEmbodiment())
log.eval.max_steps, log.samples[0].termination_reasons
```

Five steps is not enough to cross the table, so every trial ends with
the reason `max_seconds`. The log keeps both the seconds you asked for
and the steps they became.

Seconds are the fairer budget when the same task runs on robots with
different control rates. A robot commanded 50 times a second gets
five times as many steps as one commanded 10 times, but the same time
on the clock. You will meet exactly this in Part 2, where Isaac Lab's
Franka arm runs at 50 commands per second.

## Trying again

Policies are often random inside. A VLA samples its actions, and a
language model can answer differently each time. One trial per scene
can be lucky or unlucky. So a task can repeat each scene several
times. Each repeat is an **epoch**, and each epoch gets its own seed,
so it sees its own layout.

To show the effect, squeeze the budget to nine steps. Some layouts
put the cube close enough to reach in time, and some don't:

```python
tight = Task(name="nightshift-reach", scenes=scenes,
             scorer=success_at_end(), max_steps=9,
             epochs=Epochs(count=4, reducer="mean"))
(log,) = eval(tight, ScriptedPolicy(), CubePickEmbodiment())
log.results.metrics
```

Each scene ran four times. The **reducer** collapses a scene's four
scores into one, here by taking the mean. The metric then averages
across scenes as before. Here are the per-scene results:

```python
[s.reduced["success_at_end"] for s in log.samples]
```

Scene `layout-2` won all four epochs. The others won some. The
scripted policy is the same every time; only the layout changed. That
is why the epoch number goes into the trial seed. Without it, four
epochs would replay the same layout four times and tell you nothing
new.

Other reducers answer other questions. `max` asks "did it ever
succeed?" `pass_at_2` estimates the chance that at least one of two
tries succeeds. Chapter 6 comes back to them.

## Summary

- A scene is one starting condition: an id, an instruction, and a
  seed that picks the layout.
- A trial's seed mixes the run seed, the scene seed and the epoch, so
  runs repeat exactly, and `seed=None` records the seed it drew.
- A task's horizon is `max_steps` or `max_seconds`. Seconds become
  steps through the embodiment's control rate.
- Epochs repeat each scene with fresh seeds. A reducer collapses each
  scene's epochs into one score.
- A random baseline shows the task is hard enough to measure
  something.

## Exercises

1. Two runs of nightshift give different scores. Neither run passed
   `seed`. Should they have matched?
2. Why does each epoch of a scene get its own seed, instead of
   replaying the scene's seed?
3. A task says `max_seconds=60`. How many steps does a trial get on an
   arm controlled 15 times a second?
4. Your new policy scores 0.95 on a task where a random policy scores
   0.9. What does that tell you?
5. With `max_steps=9`, scene `layout-2` won every epoch. What does
   that suggest about where its cubes landed?
