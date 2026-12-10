# After the Run

A job ends with a score, but the work is not over. Scores raise
questions. Why did this agent fail that task? Was the failure fair?
Did the verifier judge it right? This chapter covers the tools for
answering them: trajectories, the analysis commands, and regrading,
which fixes a verifier without running the agent again.

## Trajectories

The reward says how a trial ended. The trajectory says how it got
there. For an agent that calls a model, it is the full record of the
conversation: the instruction it received, each message it wrote,
each tool it called with what arguments, and what came back.

Harbor has a standard format for trajectories, called ATIF, the Agent
Trajectory Interchange Format. Each agent writes its own kind of log,
and without a common format every viewer and training pipeline would
need a parser for every agent. An agent that supports ATIF writes
`trajectory.json` into its log folder, which ends up in the trial's
`agent/` folder.

An ATIF file is a list of numbered steps. Each step has a source, the
user or the agent, and a message. An agent step can also carry tool
calls and the results that came back.

```{.json .norun}
{
  "step_id": 2,
  "source": "agent",
  "message": "I'll count the 5xx lines.",
  "tool_calls": [{"tool_call_id": "call-1",
                  "function_name": "bash",
                  "arguments": {"command": "grep -c ..."}}]
}
```

The file also names the agent and model, and can hold totals for
tokens and cost. Harbor ships Python models for building and
validating these files, so a custom agent can write one in a few
lines.

## Reading them

The viewer from chapter 3 turns trajectories into a readable thread.
For a failing trial, read it from the end backwards. Find the last
moment the agent was on the right track, then the first step that
went wrong. Was the instruction unclear? Was a tool missing from the
sandbox? Did the agent run out of time while doing the right thing?
Each answer points to a different fix, and only some of them are the
agent's fault.

When there are too many trials to read, a model can read them for
you. `harbor analyze` summarizes trials, explains failures, and flags
behavior that looks like reward hacking. By default it runs Claude
Code with a small Claude model, so it needs an Anthropic API key.

```{.console .norun}
harbor analyze jobs/rules
```

And for trials run with Claude Code, `harbor trial handoff` reopens
the agent's own session on your machine. You can then ask the agent,
in plain words, why it did what it did.

## Is the verifier fair?

In chapter 9, the rule bot answered `/checkout 516.20` and got half a
point, because the instruction asked for one decimal place. Let's
run it again, now that the tasks keep their artifacts.

```console
PYTHONPATH=. harbor run -c configs/nightly.yaml \
  -a agents.rule_bot:RuleBot --job-name rules2
```

The same scores as before. Now the answer itself is on disk.

```console
cat jobs/rules2/slowest-path__*/artifacts/app/answer.txt
```

Suppose you decide this is too harsh. The number is correct, and a
real user would accept it. The fix belongs in the verifier: compare
the number as a number, with a small tolerance, instead of as text.

```{.python file="logbench/slowest-path/tests/grade.py"}
import json
from pathlib import Path

def same(a, b):
    try:
        return abs(float(a) - float(b)) < 0.05
    except ValueError:
        return False
```

The rest of the grader is unchanged, except that it calls `same` for
the second half of the score.

```{.python .append file="logbench/slowest-path/tests/grade.py"}

want = Path("/tests/expected.txt").read_text().split()
answer = Path("/app/answer.txt")
got = answer.read_text().split() if answer.exists() else []
got += ["", ""]
score = (got[0] == want[0]) / 2 + same(got[1], want[1]) / 2
with open("/logs/verifier/reward.json", "w") as f:
    json.dump({"reward": score}, f)
```

Before trusting the change, check it against the oracle.

```console
harbor run -p logbench/slowest-path -a oracle \
  --job-name sp-fixed
```

## Regrading

The rule bot's old scores were computed with the old verifier. You
could run the bot again. With a real agent, that means paying for
the model again, waiting again, and getting slightly different
behavior, since agents vary from run to run. You would no longer be
comparing the same attempts.

Regrading avoids all of that. Because the tasks use a separate
verifier, each trial saved everything the verifier needs: the
artifacts. `harbor job regrade` takes an old job and an updated
task, builds the new verifier, and grades the saved artifacts again.
No agent runs.

```console
harbor job regrade jobs/rules2 -p logbench \
  --job-name rules2-fixed
```

The `-p` flag points at the updated tasks; Harbor matches them to the
old trials by name. The result is a new job, so the old one stays as
it was.

```console
grep -h . jobs/rules2-fixed/*/verifier/reward.*
```

Harbor even prints the change: one trial went up, and the mean rose
from 0.5 to 0.667. The slowest-path trial now scores a full point,
and the other two are unchanged. The bot's attempts are the same; only the judgment
changed.

Regrading has a requirement. The old trial must have collected every
file the new verifier reads. If a new verifier wanted a file the
agent wrote but the task never declared as an artifact, there would
be nothing to regrade from. This is another reason to declare
artifacts generously and to prefer separate verifiers.

## From records to training data

Trajectories and rewards together are more than a debugging aid.
They are training data.

A trajectory that scored 1 is an example of an agent doing the task
well. Collect many and you have data for supervised fine-tuning,
where a model learns to imitate good behavior. Trajectories that
scored 0 show what to avoid.

The reward is also exactly what reinforcement learning needs. A
training loop starts many trials, collects their rewards, and nudges
the model toward the attempts that scored well. Harbor's sandboxes,
verifiers and job runner make that loop practical at scale, and its
server can route the sandboxes' model calls to a training system
instead of a public API.

This is also why reward hacking matters so much. In an evaluation, a
hacked task gives one wrong score. In training, it teaches the model
to hack.

## Summary

- A trajectory records what an agent said and did. ATIF is Harbor's
  standard format, stored as `agent/trajectory.json`.
- Read failing trajectories to decide whether the agent, the task or
  the verifier is at fault. `harbor analyze` does a first pass with a
  model.
- A verifier that judges unfairly should be fixed, then checked with
  the oracle.
- `harbor job regrade` grades an old job's artifacts with an updated
  verifier, without running the agent. It needs a separate verifier
  and the right artifacts.
- Trajectories and rewards feed fine-tuning and reinforcement
  learning.

## Exercises

1. Why is regrading better than rerunning the agent after a verifier
   fix?
2. Why must a regrade's new verifier only read files that were
   declared as artifacts?
3. Loosening a verifier raised the rule bot's score. When would
   loosening a verifier be the wrong call?
4. Why does reward hacking matter more in training than in
   evaluation?
