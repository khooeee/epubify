# Real Agents, Real Models

Everything so far has used agents that never think. That was on
purpose: oracle and nop cost nothing, run in seconds and always give
the same answer, which is what you want while building tasks. But the
point of a benchmark is to test agents that do think. This chapter
covers how Harbor runs them.

The examples here need an API key and cost money, so they are shown
without output.

## Two kinds of agent

Harbor's built-in agents come in two kinds, and the difference
explains a lot about how they behave.

An **installed agent** is a coding agent that already exists as a
command-line tool, such as Claude Code, Codex, Gemini CLI, OpenCode,
Goose or Aider. Harbor installs the tool inside the sandbox, hands it
the instruction, and lets it run exactly as it would on your own
machine. You are testing the real product, with its own prompts,
tools and habits.

An **external agent** runs its loop in Harbor, on your machine, and
reaches into the sandbox only to run commands. The main example is
Terminus 2, the agent built alongside Terminal-Bench. It is
deliberately plain: it shows the model the terminal screen, the
model replies with keystrokes, and that repeats. Because it adds so
little of its own, Terminus 2 is the usual choice for comparing
models with each other. The harness stays the same; only the model
changes.

## Naming a model

Agents that call a model take one with `-m`. The name has a provider
and a model, separated by a slash.

```{.console .norun}
export ANTHROPIC_API_KEY=...
harbor run -p logbench -a claude-code \
  -m anthropic/claude-sonnet-5-5
```

Harbor reads the provider from the name and passes the matching key
from your shell to the agent. The same task runs with Codex by
changing two words and one key.

```{.console .norun}
export OPENAI_API_KEY=...
harbor run -p logbench -a codex -m openai/gpt-5.6-sol
```

You can pass `-m` more than once to test several models in one job.
And because an installed agent runs inside the sandbox, it needs to
reach its model's API from there. As chapter 4 explained, Harbor
allows that host even when the task restricts the network.

## Tuning the agent

Most agents have options. Three flags pass them through.

- `--effort` sets the reasoning effort for agents that support it,
  from `low` up to `max`.
- `--ak` passes an agent keyword, such as `--ak max_turns=30`. Values
  are parsed, so numbers and booleans arrive as numbers and booleans.
- `--ae` sets an environment variable for the agent, such as
  `--ae MCP_TIMEOUT=20000`. Values stay strings.

```{.console .norun}
harbor run -p logbench -a terminus-2 \
  -m anthropic/claude-sonnet-5-5 \
  --effort high --ak max_turns=30
```

`harbor agent schema <agent>` lists the options an agent accepts,
with their types and defaults. Agents can also be given skills with
`--skill` and tool servers with `--mcp-config`, so you can measure
whether a skill or a tool actually helps.

## Local models

Not every model sits behind a paid API. A model served on your own
machine, through vLLM, llama.cpp or any server that speaks the
OpenAI API, works too. Point the agent at the server with
`--base-url`.

```{.console .norun}
export OPENAI_API_KEY=unused
harbor run -p logbench -a terminus-2 -m openai/my-local-model \
  --base-url http://localhost:8000/v1
```

The key is required by the client library but ignored by most local
servers. Harbor cannot look up the price or context size of a model
it has never heard of. Terminus 2 accepts that information through
`--ak model_info=...`, as a JSON object with fields such as
`max_input_tokens`.

A local model is free to run as often as you like. That makes it a
good way to shake out a new benchmark before paying for frontier
models.

## Checking before you spend

A job of five hundred trials against a frontier model is real money.
Before you start one, run it with `--dry-run`. Harbor resolves which
API key, endpoint and model each agent would use, prints that as a
table, and runs nothing. A typo in a model name is much cheaper to
find here than three hundred errors into a job.

Then start small. `-l 5` runs five tasks. Read their trajectories in
the viewer. Did the agent understand the instruction? Did it run out
of time? Did the verifier judge it fairly? Only then run the rest.

## Tokens and cost

Agents that report usage fill in the trial's `agent_result`: input
tokens, cached tokens, output tokens and the cost in dollars. The
job's `result.json` adds them up. Cost per task is worth tracking
next to the score. Two agents with the same score can differ in cost
by ten times, and that often decides which one you use.

For oracle and nop, these fields are empty, since no model was
called.

```console
jq '.agent_result.cost_usd' jobs/first/*/result.json
```

## What a fair comparison needs

Comparing agents is easy to get subtly wrong. A few rules keep it
honest.

- Run every agent on the same dataset version, and say which.
- Use the same timeouts and resources. A doubled timeout is a
  different benchmark.
- Use several samples per task, and report how many.
- Keep errors out of the score. If one agent errored on twenty tasks
  because of an API outage, rerun those trials before comparing.
- When you compare models, hold the agent fixed, and vice versa.
  Otherwise you cannot tell which one made the difference.

## Summary

- Installed agents, such as Claude Code and Codex, run inside the
  sandbox. External agents, such as Terminus 2, run their loop on the
  host and drive the sandbox from outside.
- `-m provider/model` picks the model. Harbor passes the matching API
  key from your shell.
- `--effort`, `--ak` and `--ae` tune an agent. `harbor agent schema`
  lists its options.
- `--base-url` points an agent at a local, OpenAI-compatible server.
- `--dry-run` and a small `-l` catch mistakes before they cost money.
- Trials record tokens and cost in `agent_result`.

## Exercises

1. Why is Terminus 2 a better choice than Claude Code for comparing
   two models?
2. Why might the same model score differently inside two different
   agents?
3. What would you check in the first five trajectories of a new
   benchmark run?
4. Agent A scores 0.70 at $40. Agent B scores 0.72 at $400. Which
   would you pick, and what else would you want to know?
