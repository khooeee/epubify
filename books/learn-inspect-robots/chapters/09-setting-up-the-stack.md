# Setting Up the Stack

Inspect Robots talks to Isaac Lab from inside the same Python
process. There is no server between them: the plugin imports Isaac
Lab and starts the simulator itself. So everything has to live in one
Python environment, on one machine with the right graphics card. This
chapter builds that environment, step by step, and shows what you can
already do without it.

The checks in this chapter answer three different questions.
Can Python find the right libraries? Can the plugin start Kit?
Can it load a world and read the arm? If something fails, the last
question you answered tells you where to look.

## The machine

The test machine ran Ubuntu 24.04 on an x86-64 processor with an
NVIDIA GeForce RTX 5090 Laptop GPU and driver 595.104.02. It ran
headless. The same machine can be reached over SSH from a laptop.

Check the GPU before starting a long run. A card can be almost
idle and still have little memory free. On our machine a model
server had reserved most of the card while it waited for work.
The two columns worth looking at are used and free memory.

```bash
nvidia-smi --query-gpu=name,memory.used,memory.free --format=csv
```

Allow space for the Python environment, shader caches and the robot
and table assets. The first reset can fetch files over the network.
The first camera launch can spend a while compiling shaders. A
quiet terminal at that point needn't mean the process has stopped.

## One environment for everything

Read NVIDIA's [Omniverse terms](https://docs.omniverse.nvidia.com/dev-guide/latest/common/NVIDIA_Omniverse_License_Agreement.html)
before downloading Isaac Sim. The simulator has its own licence.
Review its data collection settings too. Kit can send usage data,
even when it runs without a window. If prompted for the licence,
accept it yourself only if you agree.

Use the tagged Isaac Lab checkout. It carries a lock file, a list
of exact packages that were chosen together. Start in a directory
of your own with Git and uv installed.

```bash
git clone --branch v3.0.0 --depth 1 \
    https://github.com/isaac-sim/IsaacLab.git
cd IsaacLab
uv sync --frozen --extra isaacsim --no-dev --python 3.12
source .venv/bin/activate
```

The `isaacsim` extra matters. A plain installation of Lab 3 can
run other kinds of simulation without installing Kit. The extra
brings in Isaac Sim 6.2.0. The lock file also picks PyTorch and
its CUDA libraries. Upgrading them on their own can quietly change
the other packages the simulator relies on.

## Inspect Robots

Add the evaluator and its adapter to that active environment. The
policy, the adapter and the simulator will all import from it.

```bash
uv pip install inspect-robots==1.0.0 \
    inspect-robots-isaacsim==0.1.1
inspect-robots list embodiments
```

Look for `isaacsim` in the list. Call the command directly. A
second `uv sync` or an ordinary `uv run` in the checkout can bring
the environment back to the lock file and remove your additions.

A package on a list tells you little about the GPU. This check
also asks PyTorch to find the first card. It uses package metadata
to read the version of Sim without starting it.

```{.python .norun}
from importlib.metadata import version
import torch

print(version("isaacsim"), torch.__version__)
print(torch.cuda.get_device_name(0))
```

## The first reset

Now use the actual plugin in a fresh Python process. The name
from chapter 8 belongs to Lab 3. We give it explicitly because
plugin 0.1.1 still defaults to a task name from Lab 2.

```{.python .norun}
from inspect_robots import Scene
from inspect_robots_isaacsim import IsaacSimEmbodiment

task_id = "IsaacContrib-Lift-Cube-Franka"
scene = Scene(id="first", instruction="lift the cube")
with IsaacSimEmbodiment(task_id=task_id, control_hz=50) as sim:
    obs = sim.reset(scene, seed=0)
    print(obs.state["joint_pos"].shape, flush=True)
```

The reset started Kit, loaded the arm and returned nine joint
angles. Seven belong to the arm and two to the fingers. Counting
them is a useful first check. In chapter 10 we'll find out how
many the policy was promised.

The `with` block closes the simulator. Print anything you need
inside the block and flush it. Kit can end the Python process
during shutdown. Use a fresh process for the next example that
starts the simulator.

## What works without the simulator

The book's ordinary Python session has the plugin but no PyTorch
or simulator. Installing it makes the `isaacsim` embodiment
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

## Adding sight

The stock lift has no camera. Its successful reset proves that the
physics and the adapter work together. A policy that sees pictures
needs two more things. The scene must include a camera, and Kit
must start with rendering enabled. The ordinary plugin launcher
doesn't request it. Chapter 12 adds both pieces and checks the first
picture after a reset.

## Watching from a laptop

On a remote machine, you have two ways to see what happened. The
first is the HTML reports. `inspect-robots view logs/ --serve` serves
the index of every run, and refreshes it as new runs finish. Bind it
to the machine's network address with `--host 0.0.0.0` only on a
network you trust, because anyone who can reach it can read the logs.

The second is Rerun. If you've installed the optional viewer support,
start the Rerun viewer on your laptop, forward
its port over SSH, and add `--rerun-connect` to the run. The cameras,
joint readings and actions stream to your laptop as the trial plays.

## Summary

- The tested stack uses Lab 3.0.0, Sim 6.2.0 and Python 3.12.
- Sync the tagged checkout with the `isaacsim` extra, then add
  Inspect Robots 1.0.0 and its adapter 0.1.1.
- Listing the embodiment checks discovery. A reset tests the world.
- The stock lift needs no camera. A visual task needs a camera in
  the scene and rendering enabled at launch.

## Exercises

1. Why can't the plugin talk to an Isaac Sim running in another
   process, or on another machine?
2. Why is it useful that building the embodiment works on a laptop?
3. Why can a stock reset pass while a task with a camera fails?
4. Why should `inspect-robots view --serve --host 0.0.0.0` only be
   used on a trusted network?
