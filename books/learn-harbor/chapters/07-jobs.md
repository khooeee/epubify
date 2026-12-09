# Jobs and Config Files

So far every job has been one command with a few flags. Real
evaluations grow. You compare three agents, run each task five
times, add a custom score, and want to run the same thing again next
week. Flags stop scaling. This chapter covers what a job can do and
how to write it down.

## Running at once

A job is a queue of trials. Harbor works through it a few at a time.
`-n` sets how many trials run at once; the default is four.

On a laptop, four is about right. Each trial is a container, and
containers compete for memory and CPU. Push it too high and trials
slow down or time out, which turns into errors that are not the
agent's fault. In the cloud, where each trial gets its own machine,
jobs often run with `-n 100` or more. The limit there is usually the
model provider's rate limit, not the sandboxes.

## Running more than once

Agents are not deterministic. The same agent, given the same task
twice, may take different paths and get different results. One run
per task tells you what happened once, not what usually happens.

`-k` runs each task several times. Each run is called a sample.

```console
harbor run -p logbench -a oracle -k 2 --job-name twice
```

Six trials: three tasks, two samples each. With several samples,
Harbor also reports **pass@k**: the chance that at least one of k
attempts solves a task, averaged over tasks. Pass@1 is roughly the
mean. A large gap between pass@1 and pass@5 means the agent *can*
solve many tasks but often doesn't, which is a sign that retrying,
or a better plan, could help.

The oracle is perfectly consistent, so every number here is 1. With
a real agent, the spread between samples is half the story.

## Retries are not samples

A sample is a fresh attempt to measure the agent. A retry repeats a
trial that *errored*, because something outside the agent went wrong.
A sandbox failed to start, or the model's API returned an overload
error. `-r 3` retries each failed trial up to three times.

Harbor does not retry every error. Some say something true about the
agent: it ran out of time, or its context window overflowed. Those
are left alone, and so are errors from bad settings, such as a wrong
API key, which no retry would fix. The job's config lists the exact
exception types that are never retried.

## Timeouts

Each task sets its own limits for the agent and the verifier. A job
can stretch them all at once with `--timeout-multiplier`. A value of
2 doubles every limit, which is useful on slow hardware. Separate
multipliers exist for the agent, the verifier, agent setup and the
environment build. Use them with care: a benchmark's timeouts are
part of its definition, and scores with doubled timeouts are not the
same benchmark.

## A custom score

In chapter 5 we gave partial credit, and noted that a mean of 0.5
could mean half the tasks solved, or every task half solved. A
custom metric can report both. A metric is a script that reads every
reward and writes the scores. Harbor runs it with `uv`, which is why
it starts with a small header that lists its dependencies: none.

```{.python file="logbench/metric.py"}
# /// script
# dependencies = []
# ///
import argparse
import json
```

Harbor passes two arguments: a file of rewards, one JSON object per
line, and a path to write the result to.

```{.python .append file="logbench/metric.py"}

parser = argparse.ArgumentParser()
parser.add_argument("-i", "--input-path")
parser.add_argument("-o", "--output-path")
args = parser.parse_args()
```

A trial that errored has no reward, and shows up as `null`. Here it
counts as 0. Then the script reports the mean, plus the share of
trials that scored a full 1.

```{.python .append file="logbench/metric.py"}

rows = [json.loads(line) for line in open(args.input_path)]
rewards = [(row or {}).get("reward", 0) for row in rows]
n = len(rewards) or 1
result = {"mean": sum(rewards) / n,
          "solved": sum(r == 1 for r in rewards) / n}
with open(args.output_path, "w") as f:
    json.dump(result, f)
```

When you run a dataset published on Harbor Hub, Harbor runs the
dataset's own `metric.py` for you. For a local folder, you name the
metric in a job config.

## Config files

Every flag you pass to `harbor run` becomes a field in a job config.
You saw the result in `config.json` in chapter 3. You can also write
a config yourself, in YAML or JSON, and run it with `-c`. Here is a
job that runs two agents on logbench.

```{.yaml file="configs/nightly.yaml"}
job_name: nightly
agents:
  - name: oracle
  - name: nop
datasets:
  - path: logbench
```

A config can do things flags can't, such as attach our metric.

```{.yaml .append file="configs/nightly.yaml"}
metrics:
  - type: uv-script
    kwargs:
      script_path: logbench/metric.py
```

Before spending money, check a config with `--dry-run`. It loads
everything, counts the trials, and runs nothing.

```console
harbor run -c configs/nightly.yaml --dry-run 2>&1 | tail -n 1
```

Then run it for real.

```console
harbor run -c configs/nightly.yaml
```

There is now a table per agent, and each shows the custom `Solved`
column next to the mean. With our perfect oracle and empty nop, the
two columns agree. They part ways in chapter 9, when an agent earns
partial credit.

Flags still work alongside a config, and they win. `harbor run -c
configs/nightly.yaml -k 5` runs the same job with five samples. A
team often keeps one config per benchmark in version control, and
varies only the agent and model on the command line.

## Writing configs from flags

If you know the flags but not the YAML, let Harbor write the config.
`harbor job init` takes the same flags as `harbor run`, but saves a
config instead of running it.

```console
harbor job init configs/quick.yaml -p logbench -a oracle -l 1
```

```console
cat configs/quick.yaml
```

Only the settings you changed are written; everything else keeps
its default. `harbor job schema` prints every field a config can
hold.

## When a job stops halfway

A job of a thousand trials can be interrupted: a laptop sleeps, a
network drops, a quota runs out. Harbor keeps every finished trial on
disk, so nothing is lost. `harbor job resume` picks up where the job
left off and runs only the trials that are missing.

```{.console .norun}
harbor job resume -p jobs/nightly
```

Add `-f` with an exception name, such as `-f AgentTimeoutError`, to
throw away the trials that failed with that error and run them again.

## Summary

- `-n` sets how many trials run at once. `-k` runs each task several
  times, and Harbor reports pass@k.
- Retries (`-r`) repeat trials that errored for reasons outside the
  agent. Samples measure the agent; retries do not.
- Timeout multipliers stretch a task's limits, but change what the
  benchmark measures.
- A custom metric is a `uv` script that reads rewards and writes
  scores. Attach it with `metrics` in a job config.
- `harbor run -c <config>` runs a YAML or JSON job config. Flags
  override it. `--dry-run` checks it without running.
- `harbor job resume` finishes an interrupted job.

## Exercises

1. An agent scores pass@1 = 0.4 and pass@5 = 0.8. What does that
   suggest?
2. Why are timeout errors not retried by default?
3. Why should a published score say how many samples it used?
4. A teammate runs your config with `-n 64` on a laptop and gets many
   timeouts. What happened?
