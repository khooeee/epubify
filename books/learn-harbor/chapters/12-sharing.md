# Sharing Tasks and Results

A benchmark that lives on one laptop helps one person. Benchmarks
matter when others can run them and get the same answer, and when
results can be checked by someone who did not produce them. This
chapter covers how Harbor moves tasks, datasets and results between
people.

Most of it talks to Harbor Hub over the internet and needs an
account, so the examples are shown without output. One example, a
private registry, runs locally.

## Harbor Hub

Harbor Hub is the public home for Harbor tasks, datasets and job
results. The Harbor team describes it as a package registry, like
PyPI or npm, rather than a code host like GitHub. You develop tasks
in a Git repository as usual, then publish versions to the Hub, the
way you would publish a library.

Every task and dataset on the Hub has an `org/name`, like the names
we have used all along. Each published version is pinned by its
digest, so a version can never change after people have run it.

## Running what others published

To run a single task from the Hub, name it with `-t`. Harbor
downloads it, caches it, and runs it like a local task.

```{.console .norun}
harbor run -t hello-world/hello-world -a oracle
```

A dataset works the same way with `-d`, optionally with a version or
tag after an `@`.

```{.console .norun}
harbor run -d <org>/<dataset>@<version> -a claude-code \
  -m anthropic/claude-sonnet-5-5 -l 10
```

`harbor dataset list` shows what is available. To read a task before
running it, `harbor download` copies it into a local folder, where it
is just files like ours.

```{.console .norun}
harbor download hello-world/hello-world -o downloads
```

Reading a few tasks before you trust a benchmark is time well spent.
Look at the instructions, the Dockerfile and, above all, the tests.
By now you know what a weak verifier looks like.

## Publishing your own

Publishing needs an account. `harbor auth login` signs you in with
GitHub, through your browser. Then `harbor publish` uploads a task,
or a whole dataset.

```{.console .norun}
harbor auth login
harbor publish logbench
```

Publishing a dataset also publishes the tasks it lists from the same
folder, and its `metric.py` if it has one. Anyone who runs the
dataset from the Hub gets your custom metric automatically.

New tasks and datasets are private by default, visible only to you.
Add `--public` to share them with everyone, or share a private
package with an organization with `harbor dataset share`. `--tag`
attaches a label such as `stable`; `latest` is always added.

Before publishing, bump the version in `dataset.toml`, run `harbor
sync`, and run the oracle and nop one last time. A published version
is a promise.

## Sharing results

Results travel too. `harbor upload` sends a job folder to the Hub,
with its trials and trajectories. Add `--upload` to `harbor run` to
upload trials as they finish.

```{.console .norun}
harbor upload jobs/rules2 --public
```

Uploaded jobs are private by default. `--share` grants an
organization access, and `--public` makes the job visible to all.
Someone viewing a shared job can see its full config, every trial and
every trajectory, and can rerun it. That is the point. A score that
comes with its trajectories can be audited: anyone can check whether
the agent really solved the tasks, or found a shortcut.

The Hub also hosts leaderboards, which collect uploaded jobs for a
benchmark and rank them.

## Running in the cloud from the Hub

Add `--launch` to `harbor run`, and the Hub runs the job for you in
the cloud, instead of on your machine. It spreads the trials over
cloud sandboxes, respects each model provider's rate limits, backs
off when they push back, and pauses if something fails across the
board, such as a spent quota. You watch progress in the browser or
from the command line, and retry trials from there.

## Tasks from Git

Not every benchmark is on the Hub. Many live in Git repositories.
`--repo` runs tasks straight from a GitHub, GitLab or Hugging Face
repository, optionally pinned to a branch, tag or commit.

```{.console .norun}
harbor run --repo <org>/<repo>@v1.0 -p tasks -a oracle
```

Pin to a tag or a commit, not a branch. A branch moves, and the
benchmark moves with it.

## A private registry

A team may want a list of its datasets without publishing them
anywhere. Harbor accepts a plain JSON registry. Each entry names a
dataset version, describes it, and lists its tasks. A task can point
at a folder, as here, or at a path inside a Git repository at a fixed
commit.

```{.json file="registry.json"}
[{
  "name": "logbench", "version": "1.0",
  "description": "Questions about a web log.",
  "tasks": [
    {"name": "count-errors", "path": "logbench/count-errors"},
    {"name": "top-ip", "path": "logbench/top-ip"}
  ]
}]
```

Run a dataset from it by name and version.

```console
harbor run -d logbench@1.0 --registry-path registry.json \
  -a oracle --job-name registry
```

To release version 1.1, add a second entry with the same name and a
new version, and leave 1.0 alone. The registry can also live at a
URL, read with `--registry-url`, or at the root of a Git repository
used with `--repo`.

## Keeping a benchmark clean

Publishing a benchmark has a risk. Its tasks and answers may end up
in the training data of future models, which then score well for the
wrong reason. Two habits help.

The first is to keep the answers out of plain sight. Put expected
outputs inside the verifier's image rather than in readable text
files, or publish a public subset and keep the full set private.

The second is a canary string: a long, unique marker placed in every
task file. If a model can ever recite the marker, it has seen the
benchmark during training. `harbor init` can add one for you with
`--include-canary-strings`.

## Summary

- Harbor Hub is a registry for tasks, datasets and results. Versions
  are pinned by digest.
- `-t` runs a Hub task, `-d` a Hub dataset. `harbor download` fetches
  one to read.
- `harbor publish` uploads tasks and datasets, private unless
  `--public`.
- `harbor upload` shares job results, with their trajectories, so
  others can audit them.
- `--launch` runs a job in the cloud through the Hub.
- `--repo` runs tasks from Git, and `--registry-path` reads a private
  JSON registry.

## Exercises

1. Why does the Hub pin each version with a digest?
2. Why is a score with trajectories more trustworthy than a score
   alone?
3. Why pin `--repo` to a tag rather than a branch?
4. How does a canary string help detect that a model was trained on a
   benchmark?
