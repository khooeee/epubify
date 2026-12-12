# Logs and the Command Line

An evaluation that leaves no trace is an anecdote. The real product
of a run is its log: a file that says what was tested, with what, on
what, how it went, and how to do it again. This chapter opens the
log, looks at the records beside it, and then meets the command line,
which is how most runs are started in practice.

## Where the log goes

Every call to `eval` writes to a log folder, `logs` unless you pass
`log_dir`. Run nightshift with Sleepy into a folder of its own:

```{.python .hide}
import json, os, re, subprocess, sys
from pathlib import Path
from inspect_robots import read_eval_log

MASKS = [(r"\d{8}_\d{6}_[0-9a-f]{8}", "RUN"),
         (r"_[0-9a-f]{8}\.(json|html)", r"_xxxxxxxx.\1"),
         (r"\d{4}-\d\d-\d\dT[\d:.]+\+00:00", "TIME")]


def mask(text):
    text = text.replace(os.getcwd() + "/", "")
    for pattern, repl in MASKS:
        text = re.sub(pattern, repl, text)
    return text


def tree(root, depth=2):
    for path in sorted(Path(root).rglob("*")):
        parts = path.relative_to(root).parts
        if len(parts) <= depth:
            print(mask("  " * (len(parts) - 1) + parts[-1]))


ENV = {k: v for k, v in os.environ.items()
       if not k.startswith("INSPECT_ROBOTS")}
ENV.update(PATH=os.path.dirname(sys.executable) + os.pathsep
           + ENV["PATH"], NO_COLOR="1",
           XDG_CONFIG_HOME=os.path.abspath("config"),
           GIT_CEILING_DIRECTORIES=os.path.dirname(os.getcwd()))


def sh(command):
    out = subprocess.run(command, shell=True, env=ENV, text=True,
                         capture_output=True)
    text = (out.stdout + out.stderr).rstrip()
    if "Traceback" in text:
        head, _, tail = text.partition("Traceback")
        text = head + tail.strip().splitlines()[-1]
    print(mask(text))
```

```python
(log,) = eval(nightshift, Sleepy(), CubePickEmbodiment(),
              log_dir="night")
tree("night")
```

The book's `tree` helper lists a folder two levels deep. It also
hides the random parts of names: each run gets an id made from the
time and some random letters, shown here as `RUN`, and each log file
ends in eight random characters, shown as `xxxxxxxx`.

There are three things. The JSON file is the log itself, one per
task. The `records` folder has one sub-folder per trial, and
`actions` keeps every action that was sent, one line per step.

## Reading it back

`read_eval_log` loads a log file into the same object that `eval`
returned:

```python
path = next(Path("night").glob("*.json"))
saved = read_eval_log(str(path))
saved.results.metrics
```

The same numbers, from disk. The log also records how they were
made. Its `eval` part, the spec, holds the configuration of the run:

```python
spec = saved.eval
spec.seed, spec.inspect_robots_version, spec.policy_config
```

The run seed, the framework's version, and the policy's settings are
all there, along with the embodiment's declarations, the git commit
of your code when there is one, and every rubric with its text. That
is what "auditable" means in practice: a stranger can read the log
and know what was run.

Logs are written all at once, so a crash never leaves half a file.
They carry a schema version, so a log written today can be read by
later releases. And once a run has started, a log is always written,
even if scoring fails or the run is halted. A night of robot time is
too expensive to lose to a bug in a scorer.

## Records

Each trial's folder holds a `record.json` and a `chunks.jsonl`:

```python
first = sorted(Path("night/records").glob("*/*/record.json"))[0]
record = json.loads(first.read_text())
list(record)
```

The record has the trial's identity, its seed, how it ended, every
step and every action chunk the policy produced, the configuration
for that trial, and the events you saw in chapter 4. Anything that
looks like a password or an API key is blanked out before writing.
Every record has a unique `record_id`, so a note written about a
trial can point at exactly one trial, forever.

## Changing your mind

Nothing rewrites a log after the run. If a person later decides a
verdict was wrong, say the cube had actually slipped off after the
trial ended, they don't edit the file. They add an **annotation**: a
note with an author, a reason and a time, kept in a separate file
beside the log. The command line has `inspect-robots edit` to add one
and `inspect-robots score` to recompute the results from the log plus
its annotations. The original stays untouched, so you can always see
what the robot did, what was first decided, and who changed it.

## The command line

The `inspect-robots` command does everything `eval` does, using
registered names. The book's `sh` helper runs a command and prints
what it prints. First, what can it find?

```python
sh("inspect-robots list embodiments")
```

Two embodiments: the toy world, and the Isaac Lab arm, which appears
because its plugin is installed. `list` on its own shows every kind
of component: tasks, policies, scorers, guards and more.

Nightshift is registered only inside this Python session, so the
command line can't see it yet. Inspect Robots registers a version of
CubePick's task under the name `cubepick-reach`. Run it:

```python
sh("inspect-robots run --task cubepick-reach"
   " --policy scripted --embodiment cubepick"
   " --no-rerun --no-prompt --log-dir cli")
```

The summary names each component and where its name came from, then
the guardrails, which are on by default here, then the outcome and
the log's path, cut short here. `--no-rerun` skips the live viewer,
and `--no-prompt` stops it asking a person for verdicts. Now look at
the log:

```python
sh("inspect-robots inspect cli/*.json | tail -7")
```

That is the end of the report, cut to fit the page. Above it, the
report names the task, policy and embodiment, the time of the run, and
the git commit of the code that ran it.

`inspect-robots view` turns a log into a single HTML page, with each
scene, its rubrics, and the camera frames if they were kept.
`inspect-robots view cli/` renders every log in a folder behind one
index page, newest first, which is the easiest way to read a night's
work in the morning.

## Defaults and the simulator switch

Typing `--policy` and `--embodiment` every time gets old. A config
file holds defaults. `inspect-robots config set` writes it:

```python
sh("inspect-robots config set policy scripted")
sh("inspect-robots config set embodiment cubepick")
sh("inspect-robots config set sim_embodiment isaacsim")
```

The file is plain INI, and you can edit it by hand:

```python
sh("cat config/inspect-robots/config.ini")
```

The last line sets up the simulator switch. The usual embodiment is
meant to be your real robot. Pass `--sim` and the configured
simulator stands in, for one run, with its own settings from a
`[sim_embodiment.args]` section. Settings for the real robot, such as
serial ports, never leak into the simulated run, or back. Part 2 uses
this to point the `--sim` switch at Isaac Lab.

## Watching

Every command-line run can open a live **Rerun** viewer, which shows
the cameras, joint readings and actions as they stream past, and can
save the stream as an `.rrd` file beside the log for replay. It needs
the `rerun` extra, installed with `inspect-robots[rerun]`. Camera
frames are not kept in the log by default, because they are large;
`--store-frames` writes them to disk beside it, and
`inspect-robots video` turns them into MP4 files.

## Summary

- `eval` writes a JSON log per task, plus a folder of records with
  one sub-folder per trial.
- `read_eval_log` loads a log. Its spec holds the seed, versions,
  settings and rubrics: enough to explain and repeat the run.
- Logs and records are never rewritten. Later judgements are
  annotations kept beside them, and `score` recomputes results.
- The `inspect-robots` command runs registered components by name:
  `list`, `run`, `inspect`, `view`, `config` and more. It turns
  guardrails on by default.
- `sim_embodiment` in the config file names the simulator that
  `--sim` swaps in.

## Exercises

1. Why does Inspect Robots write a log even when scoring crashes?
2. A reviewer thinks one trial was scored wrongly. Why add an
   annotation instead of fixing the log?
3. You registered a task with a decorator in a script, not in an
   installed package. Why can't `inspect-robots run` find it?
4. What two kinds of settings does `--sim` keep apart, and why does
   that matter?
