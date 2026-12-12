# A Policy of Your Own

So far every policy came in the box. Real evaluations test policies
that someone else trained: a VLA behind a server, a language model
behind an API. To plug one in, you write a small adapter class, and
the best way to learn its shape is to write a whole policy yourself.

This chapter writes **Sleepy**, nightshift's first home-made policy.
It walks toward the cube like the scripted one, but it tires with
every plan it makes, and when it's too tired it says so and stops.

## The shape of a policy

A policy is any object with four things:

- `info`, the declaration chapter 3 read: what it emits, what it
  needs, and which ways it can end a trial;
- `config`, how it wants to be run, such as its action horizon;
- `reset(scene)`, called before each trial, to clear any memory;
- `act(observation)`, which returns an `ActionChunk`.

That is the whole protocol. There is a base class, `PolicyBase`, with
sensible defaults for a few optional hooks, but nothing requires it.

## Moving toward the cube

The heart of Sleepy is a helper that plans a short walk. It reads
the two positions from the observation's state, points from the dot
to the cube, and repeats one step of the given length:

```{.python .hide}
import numpy as np
from inspect_robots import (Action, ActionChunk, GIVE_UP,
                            PolicyConfig, PolicyInfo, Termination)
```

```python
def walk(obs, step, n=4):
    gap = obs.state["cube_pos"] - obs.state["eef_pos"]
    move = gap / np.linalg.norm(gap) * step
    return ActionChunk([Action(move) for _ in range(n)])
```

An `Action` wraps one array of numbers. An `ActionChunk` is a list of
them, played in order by the action manager. A real VLA adapter does
the same in its own way: it turns the observation into whatever its
model expects, calls the model, and wraps each row of the answer in an
`Action`. Model-specific work, such as resizing images, belongs in the
policy. The embodiment always sends raw frames.

## Ending a trial

A policy can end a trial itself, by returning a chunk with a
**terminal action**. Two kinds are defined. `done` means "I believe
I've finished." `give_up` means "I can't do this, and I'm stopping on
purpose." Each carries a reason in plain words.

Giving up is useful, not a failure of design. A robot that knows it
can't reach a shelf should stop, not flail. Chapter 6 shows how a
task can score that kind of good judgement.

Here is Sleepy's `act`. Every call costs a quarter of its energy. Its
steps shrink with its energy, and below a threshold it gives up:

```python
def act(self, obs):
    self.energy *= 0.75
    if self.energy < 0.2:
        why = "too sleepy to reach the cube"
        stop = Termination(GIVE_UP, why)
        return ActionChunk([], terminal=stop)
    return walk(obs, step=0.1 * self.energy)
```

The terminal chunk has no actions, so the trial ends without moving
again. A chunk can also carry actions and a terminal action together,
in which case the actions play first.

## The declaration

Sleepy emits the same kind of actions as the scripted policy and
needs the same readings, so its `info` borrows those. The new part is
`terminal_actions`, which says Sleepy may give up:

```python
sleepy_info = PolicyInfo(
    name="sleepy",
    action_space=scripted.info.action_space,
    observation_space=scripted.info.observation_space,
    terminal_actions=frozenset({GIVE_UP}),
)
```

Now the class itself. It borrows `act` from above, to keep each piece
short, and fills its energy at each reset:

```python
class Sleepy:
    info = sleepy_info
    config = PolicyConfig(action_horizon=4)
    act = act

    def reset(self, scene):
        self.energy = 1.0
```

## Sleepy on the night shift

```python
(log,) = eval(reach, Sleepy(), CubePickEmbodiment())
log.results.metrics
```

Three of five. The near cubes were reached before Sleepy ran out of
energy; the far ones weren't. Each trial says which way it ended:

```python
[s.termination_reasons[0] for s in log.samples]
```

The policy's stated reason is kept beside each termination:

```python
log.samples[0].termination_details
```

Notice that giving up is never counted as success, and neither would
`done` be. Ending a trial is a claim, and claims aren't evidence. The
score comes from the task's scorer, which here asks the embodiment
whether the dot really reached the cube.

## Declared means declared

Why must Sleepy list `give_up` in its `info`? Because a terminal
action that wasn't declared is treated as a bug. Here is Sleepy with
an `info` that leaves it out:

```python
class Careless(Sleepy):
    info = replace(sleepy_info, name="careless",
                   terminal_actions=frozenset())

(log,) = eval(reach, Careless(), CubePickEmbodiment())
log.status, log.results.metrics, log.results.errored_trials
```

Read that line carefully. The run finished, and the metric says 1.0.
But two trials errored. Each raised a `PolicyError` when it tried to
give up, and an errored trial is never scored, so the metric is the
mean of the three trials that did end cleanly. The log keeps the
error for each one:

```python
log.samples[0].error.splitlines()[0]
```

The lesson goes beyond terminal actions. A metric covers the trials
that were scored, so always read it next to the count of errored
trials. A typo in a policy can make it look perfect.

## The instruction

Sleepy ignores the instruction, but most policies need it. It arrives
in two places. `reset(scene)` receives the scene, instruction
included. The first observation of each trial carries it as
`observation.instruction`; later observations leave it empty. A policy
that needs the words at every step keeps them from `reset`.

## A name for the registry

Inspect Robots can find components by name. That is how the command
line works, and how logs stay readable. Registering a policy means
decorating a function that builds one:

```python
from inspect_robots import policy

@policy("sleepy")
def make_sleepy():
    return Sleepy()
```

Now `eval` accepts the name, and the same goes for the built-in
embodiment:

```python
(log,) = eval(reach, "sleepy", "cubepick")
log.eval.policy, log.results.metrics
```

A decorator registers the policy only in the running program. To make
it visible to the command line, it has to be installed as a package
that declares an entry point, which chapter 13 does for nightshift.

## Summary

- A policy is any object with `info`, `config`, `reset` and `act`.
  `act` returns a chunk of actions.
- Model-specific preprocessing belongs in the policy. Embodiments
  send raw observations.
- A terminal action, `done` or `give_up`, ends a trial with a stated
  reason. It must be declared in `info.terminal_actions`.
- Ending a trial is never scored as success by itself. Scorers decide.
- Errored trials are left out of metrics, so read metrics beside
  `errored_trials`.
- `@policy("name")` registers a factory so `eval` and logs can use the
  name.

## Exercises

1. Sleepy loses a quarter of its energy per plan. If it lost a tenth
   instead, what would you expect to happen to its score?
2. Why is an empty chunk with a terminal action allowed, but an empty
   chunk without one is not?
3. A run reports a metric of 1.0 across ten scenes. What else should
   you check before celebrating?
4. Where should a VLA adapter resize camera images to the size its
   model was trained on: in the policy or in the embodiment? Why?
