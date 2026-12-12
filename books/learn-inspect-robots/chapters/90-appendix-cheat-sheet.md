# Appendix A: Cheat Sheet {.unnumbered}

## The pieces {.unnumbered}

| Piece | What it is |
|---|---|
| Policy | The brain: observation in, actions out |
| Embodiment | The body and its world: a robot or a simulator |
| Scene | One starting setup, with an instruction and a seed |
| Task | Scenes, scoring and a budget |
| Trial | One run of one scene, from reset to end |
| Rubric | A named scorer with a sentence saying what it checks |
| Benchmark | A named, versioned list of tasks |
| Log | The record of a run, written once, never edited |

## A task {.unnumbered}

```{.python .norun}
task = Task(
    name="nightshift-lift",
    scenes=[Scene(id="cube-0", instruction="lift the cube",
                  init_seed=0)],
    rubrics=[Rubric("lifted", success_at_end(), text="...")],
    max_seconds=4.0,             # or max_steps=200
    epochs=Epochs(count=3, reducer="mean"))
```

## Running from Python {.unnumbered}

```{.python .norun}
check_compatibility(policy, embodiment, task=task)
(log,) = eval(task, policy, embodiment, log_dir="logs",
              guard=["clamp", "delta-limit"])
log.results.metrics
ok, logs = eval_benchmark(benchmark, policy, embodiment)
```

## Running from the command line {.unnumbered}

```{.bash .norun}
inspect-robots list                      # every component
inspect-robots run --task T --policy P --embodiment E
inspect-robots run --task T --policy P --sim
inspect-robots run --benchmark B --policy P --sim
inspect-robots run ... -E key=value -P key=value
inspect-robots inspect logs/run.json
inspect-robots view logs/ --serve
```

Useful `run` flags: `--epochs`, `--seed`, `--max-steps`,
`--fail-on-error`, `--store-frames`, `--no-rerun`, `--no-prompt`,
`--log-dir`, `--guard`, `--max-action-delta`,
`--disable-guardrails`.

## The config file {.unnumbered}

```{.ini .norun}
[defaults]
policy = my-vla
embodiment = my-real-franka
sim_embodiment = nightshift-franka

[sim_embodiment.args]
headless = true
```

## A policy {.unnumbered}

```{.python .norun}
class Mine(PolicyBase):
    info = PolicyInfo(name="mine", action_space=...,
                      observation_space=...,
                      terminal_actions=frozenset({GIVE_UP}))
    config = PolicyConfig(action_horizon=10)

    def act(self, obs):
        return ActionChunk([Action(...)] * 10)
```

Terminal actions must be declared. Undeclared ones make the trial an
error, and errored trials are left out of the metrics.

## Guards {.unnumbered}

- `clamp` keeps every number inside the action space's bounds.
- `delta-limit` caps how far each number moves per step, from
  `max_step` in the semantics, `max_delta`, or 5% of the range.
- On by default on the command line; opt-in from Python.
- Both need bounds. No bounds, no guardrails.

## Registering {.unnumbered}

```{.toml .norun}
[project.entry-points."inspect_robots.embodiments"]
my-arm = "my_pkg.arm:MyArm"
[project.entry-points."inspect_robots.policies"]
mine = "my_pkg.policy:Mine"
```

The other groups are `tasks`, `scorers`, `graders`, `guards`,
`benchmarks`, `sinks`, `analyzers` and `operator_inputs`, each after
`inspect_robots.`. Decorators such as `@policy("mine")` register only
in the process that runs them.

## The isaacsim embodiment {.unnumbered}

| Setting | Default |
|---|---|
| `task_id` | `Isaac-Lift-Cube-Franka-v0` |
| `num_arm_joints` | 7 (action is joints plus gripper) |
| `cameras` | `base_rgb`, 224 by 224 |
| `control_hz` | 30.0 |
| `headless` | true |
| `device` | `cuda:0` |
| `obs_group` | `policy` |
| `success_info_key` | `success` |

Plugin 0.1.1 counts any termination as success when the info
dictionary has no success key.

## Fitting an Isaac Lab task {.unnumbered}

1. Arm action: absolute, `scale=1.0`, `use_default_offset=False`.
2. Gripper: `AbsBinaryJointPositionActionCfg` with `threshold=0.5`.
3. Camera: a `TiledCameraCfg`, raw pictures, `ENABLE_CAMERAS=1`.
4. `policy` group: one term per declared name, in declared units.
5. Terminations: only success terminates.
6. Time: episode and goal timers longer than any budget; declare
   the true `control_hz`.
7. Bounds, `max_step` and labels on the action space.
8. Register the gym name with text entry points.
