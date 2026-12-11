# Reading the Results

The table at the end of `harbor run` is a summary. The real record is
on disk. Every job writes a folder, and every trial inside it writes
its own. Learning to read these folders is how you answer the
question that always follows a score: *why*?

This chapter walks through the folder from the oracle run in the [last
chapter](#chapter-2).

## The jobs folder

Harbor writes results to `jobs/` in the folder where you ran it. Each
job gets a subfolder, named by `--job-name` or, if you leave that
out, by the date and time.

```console
ls jobs
```

Inside a job folder are a few files about the job as a whole, and
one folder per trial.

```console
ls jobs/first
```

`config.json` is the job's full configuration, every setting with
every default filled in. `lock.json` pins exactly what ran.
`result.json` holds the scores. `job.log` is the job's log. The trial
folder is named after the task, plus a random suffix so that many
trials of the same task never collide.

## Inside a trial

A trial folder mirrors the trial's life: the agent, the verifier,
and the files collected in between.

```console
ls jobs/first/count-errors__*
```

The `agent/` folder holds whatever the agent logged. For a real
agent, this is where its trajectory lives. `verifier/` holds the
test's output and the reward. `artifacts/` holds files copied out of
the sandbox; chapter 10 puts it to work. `trial.log` is Harbor's own
log of the trial, step by step.

The reward is exactly what the test script wrote.

```console
cat jobs/first/*/verifier/reward.txt
```

Next to it, `test-stdout.txt` captures everything the test script
printed. Our script prints nothing, so it is empty. A test that runs
pytest would leave its full report here, and that report is the
first place to look when a score surprises you.

## The trial's result

`result.json` in the trial folder is the trial's story in one file.
It has many fields. Here are three that name what ran.

```console
jq '{task_name, trial_name, agent: .agent_info.name}' \
  jobs/first/*/result.json
```

The score sits under `verifier_result`. The reward file held a bare
number, and Harbor stored it under the name `reward`. Chapter 5
shows how a test can report several named scores at once.

```console
jq .verifier_result jobs/first/*/result.json
```

The result also records when each phase started and finished, how
many tokens the agent used and what they cost, when the agent
reports them.

## A zero and an error are different

There are two ways for a trial to go wrong, and Harbor keeps them
apart.

A **zero** means everything ran and the agent failed. The verifier
did its job and wrote 0. That is a fair score for the agent.

An **error** means something broke before a score could be written.
The image failed to build, the agent crashed, the agent ran out of
time, or the test script never wrote a reward. Harbor records the
exception in `exception_info` and counts the trial in the
"Exceptions" column. Our oracle trial had none.

```console
jq .exception_info jobs/first/*/result.json
```

Keep the two apart in your head too. A high error rate is a problem
with the task, the sandbox or your setup, not with the agent. Mixing
errors into scores makes an agent look worse than it is.

## The job's result

The `result.json` at the top of the job adds the trials up. Scores
are grouped by agent and dataset into what Harbor calls evals.

```console
jq '.stats.evals | keys' jobs/first/result.json
```

The key joins the agent's name and the dataset's. A task run on its
own, as ours was, belongs to a dataset called `adhoc`. Each eval
holds its metrics, which by default is the mean reward.

```console
jq '.stats.evals[].metrics' jobs/first/result.json
```

Each eval also lists which trials got which reward, and which trials
raised which exception. When a hundred trials score a mean of 0.62,
those lists tell you which ones to open first.

## Reproducing a run

A score is only useful if someone else can get it again. Two files
make that possible.

`config.json` records every setting the job used, including the ones
you never typed.

```console
jq '{job_name, n_samples, n_concurrent_trials}' \
  jobs/first/config.json
```

`lock.json` records exactly which version of each task ran. Harbor
hashes the task folder into a digest. If anyone changes a file in
the task, the digest changes, so you can tell whether two runs used
the same task.

```console
jq '.trials[0].task' jobs/first/lock.json
```

## The viewer

Reading JSON works, but Harbor also ships a local web viewer. Point
it at the jobs folder and open the address it prints.

```{.console .norun}
harbor view jobs
```

The viewer lists jobs, lets you filter and compare them, and opens
each trial in tabs: the trajectory step by step, the agent's files,
the verifier's output, the artifacts, the config and the log. For a
real agent, the trajectory tab is where you spend your time. You
watch what the agent thought, which commands it ran and what it saw,
and you find the moment it went wrong.

## Summary

- Every job writes a folder under `jobs/`, with one folder per trial.
- A trial folder holds the agent's logs, the verifier's output and
  reward, artifacts and a log.
- `result.json` in a trial holds its reward under `verifier_result`
  and any failure under `exception_info`.
- A zero is a fair failure. An error means no score was possible.
  Keep them apart.
- The job's `result.json` groups scores into evals, one per agent
  and dataset.
- `config.json` and `lock.json` make a run reproducible. `harbor view`
  makes it readable.

## Exercises

1. Why does each trial folder have a random suffix?
2. A job shows a mean of 0.5 with 40% exceptions. What would you
   look at first?
3. You rerun a job and get a different score. How could `lock.json`
   help you find out why?
4. Where would you look to see what a failing pytest run printed?
