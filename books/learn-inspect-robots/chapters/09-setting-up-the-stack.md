# Setting Up the Stack

Inspect Robots talks to Isaac Lab from inside the same Python
process. There is no server between them: the plugin imports Isaac
Lab and starts the simulator itself. So everything has to live in one
Python environment, on one machine with the right graphics card. This
chapter builds that environment, step by step, and shows what you can
already do without it.

The install commands in this chapter follow Isaac Lab 2.3.2's own
instructions. They were not run for this book, because the book was
built on a Mac. If a step fails, those instructions are the authority.

## The machine

You need an NVIDIA RTX graphics card with a current driver, on Linux
or Windows. On Linux, installing Isaac Sim with pip needs a system C
library, glibc, of version 2.35 or newer, which rules out Ubuntu 20.04
and older; Ubuntu 22.04 is fine. You also need plenty of free disk,
because Isaac Sim and its assets are large.

A common arrangement is a GPU machine in a rack or a cloud, reached
over SSH from a laptop. Everything in this part works that way.
Isaac Sim runs headless, and the results come back as files and web
pages.

## One environment for everything

Isaac Sim 5.x requires Python 3.11 exactly, so make the environment
with that version. With uv:

```bash
uv venv --python 3.11 isaac-env
source isaac-env/bin/activate
```

Then install Isaac Sim from NVIDIA's package index, and a PyTorch
build that matches its CUDA version:

```bash
uv pip install "isaacsim[all,extscache]==5.1.0" \
    --extra-index-url https://pypi.nvidia.com
uv pip install -U torch==2.7.0 torchvision==0.22.0 \
    --index-url https://download.pytorch.org/whl/cu128
```

Those PyTorch versions are the ones Isaac Lab 2.3.2 names for x86
Linux and Windows. Arm Linux machines use a newer pair; the Isaac Lab
instructions list it.

The first time Isaac Sim starts, it asks you to accept NVIDIA's
Omniverse License Agreement. It is a separate licence from the
open-source ones that cover Isaac Lab and Inspect Robots. Read it and
accept it yourself.

## Isaac Lab

Isaac Lab installs from its source code. Clone the release and run
its installer, which installs each of its packages into the active
environment:

```bash
git clone --branch v2.3.2 \
    https://github.com/isaac-sim/IsaacLab.git
cd IsaacLab
sudo apt install cmake build-essential
./isaaclab.sh --install
```

The installer also brings in the libraries Isaac Lab uses for
training. You won't need them for evaluation, but they do no harm.

Check that the simulator starts, with one of Isaac Lab's tutorials. It
opens an empty world and steps it:

```bash
python scripts/tutorials/00_sim/create_empty.py --headless
```

If that runs, Isaac Sim and Isaac Lab are working.

## Inspect Robots

Now add Inspect Robots and its Isaac Lab plugin to the same
environment, pinned to the versions this book was tested with:

```bash
uv pip install "inspect-robots[rerun]==1.0.0" \
    inspect-robots-isaacsim==0.1.1
```

The core of Inspect Robots asks only for NumPy, and the `rerun` extra
adds the live viewer. Neither should disturb the versions that Isaac
Sim pinned. Then call the command directly, as `inspect-robots`. Avoid
`uv run inspect-robots` inside a uv project: it re-syncs the project
to its lock file and can quietly remove what you just installed.

## A first boot

The plugin's source repository has a script that proves the
simulator can start under Inspect Robots. It builds the embodiment,
launches Isaac Sim headless, steps it three times, and prints a
verdict. If you have the repository checked out, run:

```bash
python plugins/inspect-robots-isaacsim/scripts/boot_proof.py
```

A success line names how long the launch took. Isaac Sim is slow to
start, so expect the first trial of every run to wait for it.

## What works without the simulator

Most of the plugin works on any machine, including the laptop this
book was built on. Installing it makes the `isaacsim` embodiment
appear, as chapter 7 showed. Building one reads no simulator and
starts nothing:

```{.python .hide}
from inspect_robots import Embodiment
```

```python
arm = IsaacSimEmbodiment()
isinstance(arm, Embodiment), arm.info.is_simulated
```

The object satisfies the embodiment protocol, and it says it's a
simulator. Its declarations are complete, so the compatibility check
in chapter 3 ran against it. What needs Isaac is the first reset,
because that is where the plugin launches the simulator:

```{.python .error}
arm.reset(Scene(id="lift", instruction="lift the cube"))
```

The error says what's missing and why. The first thing the plugin
imports is PyTorch, which isn't installed here, so it stops at once,
with the reason, before anything else.

This split is deliberate, and it is useful. You can write a benchmark,
pair it with a policy, and check the pair on a laptop, then move to
the GPU machine only for the part that needs one.

## Headless and cameras

The embodiment launches Isaac Sim headless by default, with no window.
That is right for a remote machine. On a workstation with a screen
you can watch the arm by passing `-E headless=false` on the command
line, or `headless=False` in Python.

Cameras are another matter. Isaac Lab refuses to create a camera
unless the simulator was launched with cameras enabled, and the
plugin doesn't ask for that. But Isaac Lab's launcher also reads an
environment variable, `ENABLE_CAMERAS`, and the plugin's launch goes
through that launcher. So set it for any run whose task has a camera:

```bash
export ENABLE_CAMERAS=1
```

The lift task as shipped has no camera, so the first runs don't need
this. Chapter 12 adds one.

## Watching from a laptop

On a remote machine, you have two ways to see what happened. The
first is the HTML reports. `inspect-robots view logs/ --serve` serves
the index of every run, and refreshes it as new runs finish. Bind it
to the machine's network address with `--host 0.0.0.0` only on a
network you trust, because anyone who can reach it can read the logs.

The second is Rerun. Start the Rerun viewer on your laptop, forward
its port over SSH, and add `--rerun-connect` to the run. The cameras,
joint readings and actions stream to your laptop as the trial plays.

## Summary

- Isaac Sim, Isaac Lab, Inspect Robots and the plugin share one
  Python 3.11 environment on a machine with an NVIDIA RTX card.
- Install Isaac Sim 5.1 with pip, a matching PyTorch, Isaac Lab 2.3.2
  from source, then the pinned Inspect Robots packages.
- Isaac Sim has its own licence agreement, which you accept yourself.
- The plugin builds, declares and checks without Isaac. Only `reset`
  and `step` need the simulator.
- Runs are headless by default. Tasks with cameras need
  `ENABLE_CAMERAS=1`.

## Exercises

1. Why can't the plugin talk to an Isaac Sim running in another
   process, or on another machine?
2. Why is it useful that building the embodiment works on a laptop?
3. A run on a new task fails at the first reset with a message about
   cameras. What do you change?
4. Why should `inspect-robots view --serve --host 0.0.0.0` only be
   used on a trusted network?
