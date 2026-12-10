# The Verifier

The verifier is the most important part of a task, and the easiest
to get wrong. The instruction says what you want. The environment
sets the stage. But the verifier decides what counts, and an agent
will be judged by what it decides, not by what you meant.

This chapter adds a second task to logbench, one with a harder
answer to check. Along the way it gives partial credit, crashes, and
gets fixed.

## The contract

Harbor asks very little of a verifier. After the agent stops, Harbor
copies `tests/` into the sandbox at `/tests` and runs `test.sh`. The
script must leave a reward in one of two files:

- `/logs/verifier/reward.txt` holds a single number.
- `/logs/verifier/reward.json` holds named numbers, such as
  `{"reward": 0.5}`.

If both exist, Harbor uses the JSON file. Everything else is up to
you. The script can run pytest, compare files, start a server and
poke it, or ask another model for its opinion. It only has to write
the reward.

## A second task

The new task asks which page is slowest on average. Its answer has
two parts, a path and a number, which makes it more interesting to
check. Start by copying the first task, since the environment and
the log are the same.

```console
cp -r logbench/count-errors logbench/slowest-path
```

The instruction spells out the exact format of the answer, down to
the rounding.

```{.markdown file="logbench/slowest-path/instruction.md"}
/app/access.log is a web server log. The last field of each line
is the response time in milliseconds. Find the path with the
highest average response time. Write the path, a space, and the
average rounded to one decimal place to /app/answer.txt.
```

The task needs its own name. The `[environment]` section stays as it
was.

```{.toml file="logbench/slowest-path/task.toml"}
[task]
name = "bedtime/slowest-path"
description = "Find the slowest page in a web log."

[agent]
timeout_sec = 300
```

```{.toml .hide .append file="logbench/slowest-path/task.toml"}

[environment]
cpus = 1
memory_mb = 1024
```

The solution adds up the times for each path, divides, and keeps the
largest average.

```{.bash file="logbench/slowest-path/solution/solve.sh"}
#!/bin/bash
awk '{t[$7] += $NF; n[$7]++}
  END {for (p in t) printf "%s %.1f\n", p, t[p] / n[p]}' \
  /app/access.log | sort -k2 -rn | head -1 > /app/answer.txt
```

```{.text file="logbench/slowest-path/tests/expected.txt"}
/checkout 516.2
```

## Partial credit

A shell `if` was enough for one number. For two parts, a few lines
of Python read more clearly. The test script just runs them.

```{.bash file="logbench/slowest-path/tests/test.sh"}
#!/bin/bash
python3 /tests/grade.py
```

The grader gives half a point for the right path and half for the
right average. An agent that finds the slow page but botches the
arithmetic still earns something.

```{.python file="logbench/slowest-path/tests/grade.py"}
import json

want = open("/tests/expected.txt").read().split()
got = open("/app/answer.txt").read().split() + ["", ""]
score = (got[0] == want[0]) / 2 + (got[1] == want[1]) / 2
with open("/logs/verifier/reward.json", "w") as f:
    json.dump({"reward": score}, f)
```

The two empty strings added to `got` stop the grader from crashing
when the answer has fewer than two words.

Partial credit is a choice, not a default. It makes scores smoother
and shows progress that pass-or-fail would hide. It also makes them
harder to read: does 0.5 mean half the tasks solved, or every task
half solved? Chapter 6 shows a way to report both.

## Check it, then break it

The oracle first.

```console
harbor run -p logbench/slowest-path -a oracle --job-name sp
```

Now nop, which should score 0.

```console
harbor run -p logbench/slowest-path -a nop --job-name sp-nop
```

It did not score 0. It scored nothing at all, and Harbor reports an
exception: `RewardFileNotFoundError`. The test's output shows why.

```console
tail -n 1 jobs/sp-nop/*/verifier/test-stdout.txt
```

Nop never wrote an answer, so the grader crashed opening it, and
never wrote a reward. Harbor cannot tell a broken verifier from a
broken agent here, so it calls it an error instead of a zero. This is
exactly what the nop check is for. A verifier must score every
possible state of the sandbox, including the empty one.

## The fix

The grader should treat a missing answer as a wrong answer.

```{.python file="logbench/slowest-path/tests/grade.py"}
import json
from pathlib import Path

want = Path("/tests/expected.txt").read_text().split()
answer = Path("/app/answer.txt")
got = answer.read_text().split() if answer.exists() else []
got += ["", ""]
```

```{.python .append file="logbench/slowest-path/tests/grade.py"}
score = (got[0] == want[0]) / 2 + (got[1] == want[1]) / 2
with open("/logs/verifier/reward.json", "w") as f:
    json.dump({"reward": score}, f)
```

Now nop gets the zero it deserves.

```console
harbor run -p logbench/slowest-path -a nop --job-name sp-nop2
```

## Several scores at once

A reward file can hold more than one number. A coding task might
score correctness and style separately.

```{.json .norun}
{"correctness": 1, "style": 0.5}
```

Harbor averages each name on its own across the job. A task that
does not report a name counts as 0 for it. So within one dataset,
give every task the same names, or the averages will mislead. Our
tasks all report one name, `reward`; a plain number in `reward.txt`
gets that name too.

## Judges and RewardKit

Some answers cannot be checked with code. Is this summary accurate?
Is this README clear? For those, the test script can call a model and
ask it to grade, which is called LLM-as-a-judge. The judge needs an
API key, which you pass to the verifier through `task.toml`. The
`${...}` form reads the value from your shell when the job starts,
after Harbor asks you to confirm.

```{.toml .norun}
[verifier.env]
ANTHROPIC_API_KEY = "${ANTHROPIC_API_KEY}"
```

Writing graders by hand gets repetitive, so the Harbor team ships a
package called RewardKit. You describe criteria, such as "this file
exists" or "this command succeeds", in Python, and judge rubrics in
TOML files. RewardKit finds them in `/tests`, runs them in parallel,
and writes `reward.json`. The whole test script becomes one line.

```{.bash .norun}
uvx --from 'harbor-rewardkit==0.2.*' rewardkit /tests
```

## A good verifier

Most broken benchmarks are broken in the verifier. A few habits help.

- Check the outcome, not the method. Test the answer file, not
  whether the agent used `awk`.
- Be exactly as strict as the instruction. If it says "rounded to
  one decimal place", then `516.20` is arguably wrong. If you would
  accept it, say so in the instruction, or loosen the check.
- Score every state, including empty and garbage ones.
- Use absolute paths, so the script works from any folder.
- Keep the answer out of the agent's reach. Ours lives in `tests/`,
  which arrives after the agent has gone.

## Summary

- The verifier is `tests/test.sh`. It must write
  `/logs/verifier/reward.txt` or `/logs/verifier/reward.json`.
- Rewards can be partial, and a JSON reward can hold several named
  scores.
- If no reward is written, the trial is an error, not a zero. Nop
  finds verifiers that crash on an empty sandbox.
- Pass secrets to the verifier with `[verifier.env]` and `${VAR}`.
- RewardKit and LLM judges handle answers that code cannot check.

## Exercises

1. Why does Harbor treat a missing reward as an error rather than a
   zero?
2. An agent writes `/checkout 516.2` followed by a blank line. What
   does our grader give it?
3. A dataset has one task reporting `{"reward": 1}` and another
   reporting `{"score": 1}`. What averages would Harbor show?
4. Why is it risky for a verifier to download its test data from the
   internet while grading?
