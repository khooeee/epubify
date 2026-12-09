# Appendix A: Cheat Sheet {.unnumbered}

## A task {.unnumbered}

```{.text .norun}
task.toml           settings
instruction.md      what the agent is told
environment/        Dockerfile and files for the sandbox
solution/solve.sh   what the oracle runs
tests/test.sh       writes /logs/verifier/reward.txt
```

## task.toml {.unnumbered}

```{.toml .norun}
artifacts = ["/app/answer.txt"]       # before any section
[task]
name = "org/name"
[agent]
timeout_sec = 300
[environment]
cpus = 1
memory_mb = 1024
```

```{.toml .norun}
[environment]
network_mode = "no-network"   # or "public", "allowlist"
[verifier]
environment_mode = "separate" # grade in a fresh sandbox
[verifier.env]
ANTHROPIC_API_KEY = "${ANTHROPIC_API_KEY}"
```

## Running {.unnumbered}

```{.console .norun}
harbor run -p task -a oracle          # one task
harbor run -p dataset -a nop          # every task in a folder
harbor run -p dataset -a claude-code -m anthropic/<model>
harbor run -c job.yaml                # from a config
harbor run -d org/dataset@1.0 -a oracle   # from the Hub
harbor run -t org/task -a oracle      # one Hub task
```

## Run options {.unnumbered}

| Flag | Meaning |
|---|---|
| `-k 5` | five samples per task |
| `-n 8` | eight trials at once |
| `-r 3` | retry errored trials up to three times |
| `-i 'top-*'` / `-x` | include / exclude tasks |
| `-l 10` | at most ten tasks |
| `-e modal` | sandbox provider |
| `--ak key=value` | option for the agent |
| `--job-name name` | name the job folder |
| `--dry-run` | show the plan, run nothing |

## Results {.unnumbered}

```{.text .norun}
jobs/<job>/result.json                 scores and metrics
jobs/<job>/lock.json                   exactly what ran
jobs/<job>/<trial>/result.json         one trial's result
jobs/<job>/<trial>/agent/              agent logs, trajectory
jobs/<job>/<trial>/verifier/           reward, test output
jobs/<job>/<trial>/artifacts/          collected files
```

## Jobs {.unnumbered}

```{.console .norun}
harbor view jobs                      # browse in a browser
harbor job resume -p jobs/<job>       # finish a stopped job
harbor job regrade jobs/<job> -p <tasks> --job-name <new>
harbor analyze jobs/<job>             # model reads trials
```

## Tasks and datasets {.unnumbered}

```{.console .norun}
harbor init org/name --task           # new task
harbor init org/name --dataset        # new dataset manifest
harbor sync <dataset>                 # update digests
harbor lint <task>/                   # check without running
harbor check <task>                   # model reviews a task
harbor task start-env -p <task>       # shell into a sandbox
```

## Custom agent {.unnumbered}

```{.python .norun}
class MyAgent(BaseAgent):
    @staticmethod
    def name(): return "my-agent"
    def version(self): return "1.0"
    async def setup(self, environment): pass
    async def run(self, instruction, environment, context):
        result = await environment.exec("ls")
```

```{.console .norun}
PYTHONPATH=. harbor run -p <task> -a my_module:MyAgent
```

## Multi-step {.unnumbered}

```{.toml .norun}
multi_step_reward_strategy = "mean"   # or "final"
[[steps]]
name = "first"         # steps/first/{instruction.md,tests,...}
min_reward = 1.0       # stop if this step scores less
[[steps]]
name = "second"
```

## Sharing {.unnumbered}

```{.console .norun}
harbor auth login
harbor publish <dataset> --public
harbor upload jobs/<job> --public
harbor download org/name -o downloads
```
