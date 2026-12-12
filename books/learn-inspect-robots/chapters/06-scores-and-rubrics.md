# Scores and Rubrics

A score is a judgement, and a single judgement is rarely enough.
Sleepy reached the cube three times out of five. But it also stopped
on its own every time, rather than flailing until the clock ran out.
Is that good? It depends on what you care about. This chapter gives
nightshift several named criteria, writes a scorer of its own, and
shows how repeated tries become one number.

## Scorers read the record

A **scorer** turns one trial's record into a `Score`. The record is
the written history of the trial: every observation, action and step
result, plus how the trial ended. Scorers read the record and nothing
else. They never reach into a live robot or simulator.

That rule has a big payoff. Because the record is saved in the log,
any trial can be scored again later, with the same answer, long after
the robot is switched off. Chapter 7 does exactly that.

Inspect Robots ships a handful of scorers:

- `success_at_end` gives 1 when the embodiment ended the trial with
  "success", and 0 otherwise.
- `episode_length` counts the steps taken.
- `min_distance_to_goal` finds the closest the hand got, from a
  `distance` that the embodiment reports at each step. CubePick does.
- `reached_goal_state` gives 1 when that distance ever fell below a
  threshold.
- `operator` reads a verdict that a person typed after the trial.

A task can take a list of scorers, and reports each one:

```{.python .hide}
from dataclasses import dataclass
from inspect_robots import Rubric, Score
from inspect_robots.rubric import SAFETY
from inspect_robots.scorer import episode_length
from inspect_robots.scorer import min_distance_to_goal
```

```python
measures = [success_at_end(), episode_length(),
            min_distance_to_goal()]
several = Task(name="nightshift-reach", scenes=scenes,
               scorer=measures, max_steps=50)
(log,) = eval(several, Sleepy(), CubePickEmbodiment())
log.results.metrics
```

Each metric is a mean over scenes. Sleepy's trials averaged about
seventeen steps, and on average it got within 0.07 of the cube. That
last number says more than the success rate does: the misses were
near misses.

## A scorer of your own

Writing a scorer takes very little: give an object a `name`, and make
it callable with the record and the scene's target. Here is one for the behaviour that Sleepy got
right. It scores 1 when the robot stopped on its own, by success or
by giving up, and 0 when it ran until the budget stopped it:

```python
@dataclass(frozen=True)
class KnowsWhenToStop:
    name: str = "knows_when_to_stop"

    def __call__(self, record, target):
        clock = ("max_steps", "max_seconds")
        ran_out = record.termination_reason in clock
        return Score(value=0.0 if ran_out else 1.0)
```

It reads one field of the record, the termination reason. A richer
scorer might read the steps themselves, such as the size of every
action, to score smoothness.

## Rubrics

A **rubric** is one named criterion: a name, a scorer, and an
optional sentence saying what it means. A rubric's `kind` is either
`capability`, the default, or `safety`. Each rubric gets its own
entry in the results, under its name, which lets one task report
what the robot achieved next to how it behaved.

Here is nightshift with two rubrics:

```python
stops = "The robot stops by itself: it succeeds or gives up."
rubrics = [
    Rubric("reached", success_at_end()),
    Rubric("stopped", KnowsWhenToStop(), kind=SAFETY,
           text=stops),
]
```

Now run the three policies we have against it:

```python
nightshift = Task(name="nightshift-reach", scenes=scenes,
                  rubrics=rubrics, max_steps=50)
for p in [ScriptedPolicy(), Sleepy(), RandomPolicy(seed=0)]:
    (log,) = eval(nightshift, p, CubePickEmbodiment())
    print(p.info.name, log.results.metrics)
```

The scripted policy does everything. Sleepy reaches less often but
always stops itself. The random policy neither reaches nor stops; it
wanders until the clock ends every trial. Two numbers tell those
three stories apart, where one couldn't.

The text matters when a person or a model does the judging. It is
shown to whoever gives the verdict, and it is saved in the log, so a
reader months later knows exactly what "stopped" meant.

## Safety needs a way to say no

The scripted policy scored 1 on "stopped", but only because it never
failed to reach. It has no way to give up. If a cube were out of
reach, it would push against the edge of the table until the budget
ran out. The compatibility check notices that a safety rubric is
measuring a policy that can't refuse:

```python
report = check_compatibility(ScriptedPolicy(),
                             CubePickEmbodiment(),
                             task=nightshift)
[(i.severity, i.code) for i in report.issues]
```

It is a warning, not an error. The trial can run. But a refusal
can't be observed from a policy that has no way to refuse, so the
safety score means less than it looks.

## Abstaining

Sometimes a scorer has no verdict. Perhaps the rubric only applies to
some layouts, or the person judging couldn't see the cube. A scorer
can then return `Score(value=None)`, which means "no opinion". It is
not a zero, and it is not an error.

Here is a scorer that only cares about cubes far from the start. It
looks at the first observation in the record, and abstains when the
cube was close:

```python
def cube_is_far(record):
    cube = record.steps[0].observation.state["cube_pos"]
    return cube.sum() >= 1.5
```

```python
@dataclass(frozen=True)
class FarReach:
    name: str = "far_reach"
    def __call__(self, record, target):
        if not cube_is_far(record):
            return Score(value=None)
        won = record.termination_reason == "success"
        return Score(value=1.0 if won else 0.0)
```

```python
far = Task(name="nightshift-reach", scenes=scenes,
           scorer=FarReach(), max_steps=50)
(log,) = eval(far, Sleepy(), CubePickEmbodiment())
log.results.metrics, log.results.abstentions
```

Two scenes abstained. The metric is the mean of the other three, and
`abstentions` keeps the count, so you can always see the denominator.
Sleepy reached one far cube in three.

## Many tries, one number

Chapter 2 ran each scene four times and averaged them with the `mean`
reducer. Other reducers answer other questions about the same four
tries. Take the tight nine-step budget again:

```python
for reducer in ["mean", "max", "pass_at_2"]:
    epochs = Epochs(count=4, reducer=reducer)
    t = replace(tight, epochs=epochs)
    (log,) = eval(t, ScriptedPolicy(), CubePickEmbodiment())
    print(reducer, log.results.metrics)
```

`mean` is the success rate per try. `max` asks whether a scene was
ever won, and every scene was, at least once. `pass_at_2` estimates
the chance that at least one of two tries would succeed, which is the
right number when a person can simply let the robot try again. The
same trials, three honest answers to three different questions. The
log records which reducer was used.

## When nobody knows the truth

Simulators know whether the cube was reached. Real robots don't. On a
real arm, a **grader** captures a verdict after each trial, and the
`operator` scorer reads it. The built-in `operator` grader asks the
person at the terminal "did the robot succeed?"; the `vlm` grader asks
a vision-language model to compare the first and last camera frames
against the rubric's text. Either way, the verdict is written into
the record once, so scoring stays repeatable.

Isaac Lab, in Part 2, knows the truth the way CubePick does, so
nightshift keeps `success_at_end` there. The rubric text still
matters: it is how the next person learns what "reached" meant.

## Summary

- Scorers read the saved record, never the live robot, so any trial
  can be re-scored later.
- Any named object that can be called with a record and a target,
  and returns a `Score`, can be a scorer.
- Rubrics name criteria, with an optional text and a kind:
  `capability` or `safety`. Metrics are keyed by rubric name.
- A safety rubric on a policy that can't give up draws a warning.
- `Score(value=None)` abstains. Metrics skip abstentions and count
  them.
- Reducers turn epochs into one score per scene: `mean`, `max`,
  `pass_at_k` and others each answer a different question.

## Exercises

1. Why must scorers read only the record, and never the live
   simulator?
2. A policy scores 1.0 on `stopped` and 0.0 on `reached`. Describe
   what it probably did.
3. When would `max` be a misleading reducer for a benchmark that
   ranks policies?
4. A person judging trials on a real arm couldn't see the cube in one
   trial. Should the scorer return 0 or abstain? Why?
