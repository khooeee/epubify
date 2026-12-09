# The Sandbox

The agent's whole world is the sandbox. It sees only what the
environment puts there, and it can only use what the environment
allows. Get the sandbox right and a score measures the agent. Get it
wrong and the score measures luck: a slow network, a missing tool, a
package that changed overnight.

This chapter covers how Harbor builds the sandbox, how to limit it,
and where else it can run.

## From Dockerfile to sandbox

By default, Harbor turns `environment/Dockerfile` into a Docker image
and starts a container from it. The `environment/` folder is the
build context, which is why our log file sits beside the Dockerfile.

Harbor names each image after a hash of the environment folder, and
reuses it on the next run. That is why your second run of a task starts faster
than the first. If you change something the hash cannot see, such as
a base image that was updated upstream, ask for a fresh build with
`--force-build`.

A task does not have to build anything. If an image already exists in
a registry, name it in `task.toml` and drop the Dockerfile.

```{.toml .norun}
[environment]
docker_image = "ghcr.io/acme/log-tools:1.4"
```

Prebuilt images start faster and never break at build time, which
matters when a job runs thousands of trials. The cost is that the
image now lives outside the task folder, so the task is less
self-contained. For an image you depend on, pin it to an exact
version, or better, to a digest.

## Making builds repeatable

A Dockerfile that runs `pip install pandas` gets a different pandas
next month. Your benchmark changes without anyone touching it, and
old scores stop being comparable with new ones.

The cure is to pin everything: the base image, every package and
every download. A pinned environment gives every agent, on every
day, the same starting point. Harbor's linter, covered in chapter 10,
warns about Python packages installed without exact versions.

## Limits on resources

An agent can run anything, including a command that eats all the
memory on your laptop. Limits protect the host, and they also make
the task fairer, since every agent gets the same machine.

Limits go in the `[environment]` section of `task.toml`. Let's give
our task one CPU and a gigabyte of memory, which is plenty for
reading a log.

```{.toml .append file="logbench/count-errors/task.toml"}

[environment]
cpus = 1
memory_mb = 1024
```

The oracle still solves it inside those limits.

```console
harbor run -p logbench/count-errors -a oracle --job-name small
```

There are also settings for disk space, GPUs and even the type of
GPU. A task that needs a GPU will only run on a sandbox that can
provide one. You can override all of these for a job from the
command line, with flags such as `--override-memory-mb`.

## Limits on the network

Network access is a big decision. An agent with the internet can
install what it needs, which is realistic. It can also search for the
answer, which is cheating. And a test that downloads things at
grading time can fail when a website is down.

Harbor has three network modes. `public` is the default and allows
everything. `no-network` cuts the sandbox off completely. `allowlist`
allows only the hosts you list in `allowed_hosts`.

Our task needs nothing from outside, so it could be cut off
entirely.

```{.toml .norun}
[environment]
network_mode = "no-network"
```

We leave logbench on the default, because Harbor prints an extra
notice on every restricted run, and that would crowd the output in
the rest of this book. In a real benchmark, restrict the network
whenever the task allows it.

You can set the mode separately for each phase. `[environment]` sets
the starting point. `[agent]` overrides it while the agent works, and
`[verifier]` while the test runs. A common pattern lets the sandbox
install the agent from the public internet, then allows the agent
only a short list of hosts while it works.

What about the agent's model? An agent like Claude Code runs inside
the sandbox and must reach its model's API. When you restrict the
network, Harbor automatically allows the agent's model endpoint. It
also turns off the built-in web search of agents that have one, so
the agent cannot look up the answer.

## Other settings

A few more environment settings are worth knowing by name.

- `env` passes environment variables into the sandbox. A value like
  `"${API_TOKEN}"` is read from your own shell when the job starts.
- `workdir` sets the folder where commands run, overriding the
  Dockerfile's `WORKDIR`.
- `healthcheck` runs a command until it succeeds before the agent
  starts. Use it when the environment starts a server that takes a
  while to come up.
- `[agent] user` runs the agent as a non-root user. Chapter 10 shows
  why that matters.

A task can also use a `docker-compose.yaml` instead of a Dockerfile.
Then the sandbox is several containers, such as an app and its
database, and the agent works in the main one.

## Poking around

When a task misbehaves, you want to stand where the agent stands.
`harbor task start-env` builds the environment and drops you into a
shell inside it, with the solution and tests copied in.

```{.console .norun}
harbor task start-env -p logbench/count-errors
```

From there you can run the solution by hand, run the test, and see
exactly what an agent would see. This is the fastest way to debug a
task that the oracle fails.

## Other sandboxes

Docker on a laptop is fine for a handful of trials. A real benchmark
might run five hundred trials, each needing a few minutes and a few
gigabytes. For that, Harbor can start sandboxes in the cloud instead.
It knows many providers.

```console
harbor environment list | grep -E 'docker|daytona|modal|e2b'
```

Switching is one flag. The task does not change; the same Dockerfile
builds the same sandbox on a different provider.

```{.console .norun}
harbor run -p logbench/count-errors -a oracle -e modal -n 50
```

Each provider needs its own account and API key, and each supports a
slightly different set of features. Not every provider supports
every network mode, for example. The docs keep a table of what works
where. Since the task is the same everywhere, a sensible habit is to
build and check tasks locally with Docker, then run the big job in
the cloud.

## Summary

- The environment is usually a Dockerfile, built from the
  `environment/` folder. `docker_image` uses a prebuilt image instead.
- Pin base images, packages and downloads so the sandbox is the same
  on every run.
- `[environment]` sets limits on CPUs, memory, disk and GPUs.
- `network_mode` is `public`, `no-network` or `allowlist`, and can
  differ between the agent and verifier phases.
- `harbor task start-env` opens a shell inside a task's sandbox.
- `-e` runs the same task on a cloud sandbox provider.

## Exercises

1. Why might a benchmark's scores drift over months if its
   Dockerfile runs `pip install requests` without a version?
2. When would you choose `allowlist` over `no-network`?
3. Why does Harbor turn off an agent's web search when the network
   is restricted?
4. A task passes the oracle locally but fails on a cloud provider.
   What would you check?
