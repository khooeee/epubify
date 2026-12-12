# The Control Loop

Once the check passes, a trial is one loop. The policy proposes
actions, something reviews each action, the embodiment carries it
out, and everything is written down. This chapter walks around that
loop once, slowly, and looks at the two pieces that sit between the
policy and the robot: the action manager and the guard.

## One turn of the loop

A trial starts with a reset, which returns the first observation.
Then, each step:

1. The **action manager** picks the next action. Usually that means
   playing the next action from a plan the policy already made, and
   sometimes it means asking the policy for a new plan.
2. A **guard** reviews the action. It can pass it, clamp it to safe
   limits, or veto it outright.
3. The embodiment's `step` carries the action out and returns a new
   observation, plus whether the trial is over.
4. All of it goes into the trial's **record**.

The loop stops when the embodiment reports an outcome, when the
budget runs out, or when the policy declares itself finished. Each of
those is a different termination reason in the log.

## Plans, not single moves

A large VLA can take a tenth of a second or more to think. A robot arm
often wants a new command fifty times a second. If the policy had to
think before every command, the arm would stutter. So most VLAs
predict a **chunk**: a short sequence of future actions, played one
after another without asking the policy again. Playing a plan without
looking is called open-loop control.

The number of actions in a chunk is the policy's **action horizon**.
The scripted policy plans four steps at a time:

```python
policy = ScriptedPolicy()
policy.config
```

The policy counts how often it's asked, starting again each trial.
Run nightshift and look at the count for the last trial:

```python
(log,) = eval(reach, policy, CubePickEmbodiment())
policy.num_inferences
```

Three plans of up to four steps were enough for that layout. Thinking
three times instead of nine is the whole point of chunking.

## Replanning

Open loop has a cost: the world can change while the plan plays out.
The cube might slip, or an earlier step might fall short. So the
action manager can ask for a fresh plan before the current one runs
out. Ask after every step and you get fully closed-loop control:

```python
from inspect_robots.action_manager import DefaultActionManager
every_step = DefaultActionManager(replan_interval=1)
(log,) = eval(reach, policy, CubePickEmbodiment(),
              action_manager=every_step)
policy.num_inferences, log.stats.total_steps
```

Nine plans for the same trial, and the same 45 steps over the five
scenes. In this toy world nothing surprises the policy, so looking
more often changes nothing except the cost. On a real arm, or in a
physics simulator, the trade is real: more plans means faster
reactions and slower runs.

The manager can also replan when something specific happens. It
takes **triggers** that look at each observation. Two ship with
Inspect Robots: one fires when the guard had to clamp an action to
the robot's limits, a sign the plan was heading somewhere the arm
can't go; the other fires when a gripper that was holding something
closes further on its own, which is what happens when the object slips
out of its fingers.

Action managers can do more than pick actions. Some VLAs are trained
to blend overlapping chunks, a trick called temporal ensembling, and
the manager is where that lives. The point of the design is that none
of this touches the loop itself. Chunking, replanning and blending
are all choices about which action comes next.

## The guard

Between the plan and the robot sits a guard. It is the last line of
defence against an action that would damage something. Inspect
Robots ships two:

- `clamp` keeps every number inside the action space's bounds.
- `delta-limit` stops any number changing too much in one step. For
  an absolute target, such as a joint angle, it limits the jump from
  the last approved action. For a move, it limits the size of the
  move itself.

To see one work, make the scripted policy hasty. It now plans steps
three times longer than the world allows:

```python
hasty = ScriptedPolicy(max_step=0.3)
(log,) = eval(reach, hasty, CubePickEmbodiment(),
              guard=["clamp"])
events = log.samples[0].events[0]
clamps = [e for e in events if e["kind"] == "approval"]
clamps[0]["data"]["guards"]
```

The first action asked for a move of about 0.2 in each direction. The
clamp cut both to the bound of 0.1, and the log kept the action
before and after. Every change a guard makes is recorded this way, so
a reviewer can always tell what the policy asked for from what the
robot did.

A tighter delta limit slows the dot down. It still gets there, but
the trials take longer:

```python
careful = ["clamp", "delta-limit:max_delta=0.05"]
(log,) = eval(reach, ScriptedPolicy(), CubePickEmbodiment(),
              guard=careful)
log.results.metrics, log.stats.total_steps
```

Seventy-four steps instead of 45. On a new robot, starting slow is a
good habit.

## Guards need limits

From Python, guards are opt-in, as above. The command line, which
chapter 7 covers, turns both on for every run unless you pass
`--disable-guardrails`.

Both guards work out their limits from the action space. If the
embodiment declares no bounds, there is nothing to clamp to, and the
delta limit can't pick a sensible default:

```{.python .error}
from inspect_robots.guard import build_guard
build_guard(["delta-limit"], arm.info.action_space)
```

That is the Isaac Lab arm from the last chapter. Its action space has
a shape and semantics, but no bounds. The command line copes by
skipping both guards with a warning, which means a run on it is
unguarded unless you give a limit yourself. Chapter 13 fixes this
properly, by giving the arm the Franka's real joint limits.

## How time passes

The loop adds no waiting of its own. It calls `step` again as soon as
the last one returns. A simulator therefore runs as fast as the
computer allows, which is what you want for an overnight benchmark.
A real robot must keep to its own control rate, so its `step` waits
until it's time for the next command, and it declares a capability
called `self_paced` to say so.

That makes the step, not the second, the loop's unit of time. A
budget given in seconds is turned into steps once, at the start, from
the declared control rate. If the declared rate is wrong, the budget
is wrong too. Part 2 runs into exactly that.

## When things go wrong

Not every trial ends cleanly, and the loop sorts failures by how
dangerous they are. If the policy crashes or returns nonsense, such
as a missing number, that is a `PolicyError`. The trial is recorded
as errored, never scored, and the run moves on, unless you told `eval`
to stop after a certain number of errors.

If the embodiment faults, or a guard aborts for safety, the run
always stops. A guard that crashes counts as a safety abort too,
because a broken guard can no longer vouch for anything. A faulted robot never starts the next trial on its own,
because nobody is there to check it at three in the morning. Even
then, the steps that did run are kept and written to the log.

## Summary

- A trial is one loop: the action manager picks an action, a guard
  reviews it, the embodiment steps, and the record grows.
- Policies plan chunks of several actions. The action manager plays
  them open-loop and asks for a new plan when the chunk runs out, on a
  fixed interval, or when a trigger fires.
- `clamp` and `delta-limit` guard every action and record every
  change they make. The command line turns them on by default.
- Guards take their limits from the action space. An embodiment with
  no bounds gets no automatic protection.
- The loop adds no waiting. Simulators run flat out; real robots pace
  themselves.

## Exercises

1. A VLA takes 0.2 seconds per answer and the arm wants 20 commands a
   second. Roughly how long a chunk does the policy need to keep the
   arm busy?
2. Why might replanning every step help on a real arm, even though it
   made no difference in CubePick?
3. The clamp guard changed an action. Where would you look to find
   what the policy originally asked for?
4. Why does a guard that crashes stop the whole run, instead of just
   failing one trial?
