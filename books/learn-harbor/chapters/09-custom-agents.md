# Writing Your Own Agent

Sooner or later you will want to test an agent that Harbor does not
know: your company's agent, a research prototype, or a new idea for
how an agent should plan. Harbor makes this a small job. An agent is
a Python class with a few methods. This chapter writes one.

## The idea

Our agent will not call a model. It will be a rule-based bot: it
reads the instruction, looks for a phrase it recognizes, and runs a
shell command it has ready for that phrase. It is a poor agent, which
makes it a useful one. Its answers are predictable, it costs nothing,
and it fails in ways we can study.

Here are its rules. Each phrase maps to a command that writes an
answer.

```{.python file="agents/rule_bot.py"}
from harbor.agents.base import BaseAgent

RULES = {
    "server error": "grep -c ' 5[0-9][0-9] ' access.log",
    "IP address": "awk '{print $1}' access.log | sort | uniq -c"
                  " | sort -rn | awk 'NR == 1 {print $2}'",
```

The last rule finds the slowest path. It prints the average with two
decimal places, although the instruction asked for one. Remember
that.

```{.python .append file="agents/rule_bot.py"}
    "average": "awk '{t[$7] += $NF; n[$7]++} END {for (p in t)"
               " printf \"%s %.2f\\n\", p, t[p] / n[p]}'"
               " access.log | sort -k2 -rn | head -1",
}
```

## The agent class

An agent extends `BaseAgent`. It needs a name and a version, which
Harbor records with every trial so you can tell results apart later.

```{.python .append file="agents/rule_bot.py"}

class RuleBot(BaseAgent):
    @staticmethod
    def name():
        return "rule-bot"

    def version(self):
        return "1.0"
```

Then two methods do the work. `setup` runs once, before the agent
starts; it is where an agent would install tools in the sandbox. Ours
needs nothing.

```{.python .append file="agents/rule_bot.py"}

    async def setup(self, environment):
        pass
```

`run` is the agent itself. It gets the instruction, the sandbox, and
a context object for reporting what happened.

```{.python .append file="agents/rule_bot.py"}

    async def run(self, instruction, environment, context):
        for words, cmd in RULES.items():
            if words in instruction:
                await environment.exec(f"{cmd} > answer.txt")
                context.metadata = {"rule": words}
```

`environment.exec` runs a shell command in the sandbox, in its
working folder, and returns its output and exit code. That one call
is enough to build any agent. A real agent would call a model, run
what the model suggests, show the model the output, and loop.

The context is where an agent reports tokens, cost and anything else
worth keeping. Ours records which rule fired.

## Running it

Custom agents are not registered by name. Instead you give Harbor
the import path, `module:Class`. The module must be importable, so
we add the current folder to Python's path. Let's use the nightly
config from chapter 7, so that we get the custom metric too. The
`-a` flag replaces the config's agents.

```console
PYTHONPATH=. harbor run -c configs/nightly.yaml \
  -a agents.rule_bot:RuleBot --job-name rules
```

Now the two columns from chapter 7 disagree. The mean is 0.5, but
only a third of the tasks were fully solved. Let's see which.

```console
grep -h . jobs/rules/*/verifier/reward.*
```

The trials are listed in task order: `count-errors`, `slowest-path`
and `top-ip`. The first scored 0, the second half a point, the third
a full point. The metadata confirms which rule fired for each.

```console
jq -c '.agent_result.metadata' jobs/rules/*/result.json
```

## Reading the failures

Each failure has a cause worth understanding.

`count-errors` scored 0. The bot's pattern, a space, a 5, two digits
and a space, matches status codes. It also matches response sizes
such as 563 bytes, which sit in the next field. The bot overcounts.
This is a classic agent mistake: a quick pattern that looks right
and is not. The verifier caught it because it checks the answer, not
the method.

`slowest-path` scored 0.5. The bot found the right path, but wrote
`516.20` where the instruction asked for one decimal place. Is that
wrong? The number is right; only the format differs. Our verifier
compares text, so it said no. Chapter 11 comes back to this, because
it is a question about the verifier as much as the agent.

`top-ip` scored 1. The bot happened to have the right command.

## Installed agents

`RuleBot` is an external agent: its loop runs in Harbor, and it
reaches into the sandbox through `exec`. Harbor's docs recommend the
other kind for most new agents. An installed agent extends
`BaseInstalledAgent`. Its `install` method puts the agent's own
program in the sandbox, and `run` starts it with the instruction.

```{.python .norun}
class MyAgent(BaseInstalledAgent):
    async def install(self, environment):
        await self.exec_as_agent(environment,
                                 command="pip install my-agent")
```

The agent then runs where the files are, just as it would for a
user. `exec_as_root` handles system packages. A `configure` method
runs on every trial, for steps such as writing credentials, which
must happen even when installation is skipped. And a method called
`populate_context_post_run` reads the agent's logs after it finishes,
to fill in tokens, cost and the trajectory.

Choose an external agent only when the loop must stay outside the
sandbox, for example because it keeps state across trials or needs
hardware the sandbox lacks.

## Options and models

Whatever you pass with `-m` arrives as `self.model_name`. Keyword
options passed with `--ak` arrive as arguments to the agent's
`__init__`, so an agent can declare its own settings, such as a turn
limit, and users can set them from the command line. That is all the
built-in agents do, too; Claude Code and Terminus 2 are classes like
this one, only longer.

## Summary

- A custom agent is a class that extends `BaseAgent` and defines
  `name`, `version`, `setup` and `run`.
- `run` receives the instruction, the sandbox and a context.
  `environment.exec` runs commands in the sandbox.
- The context records tokens, cost and metadata in the trial result.
- Run a custom agent with `-a module:Class`, with the module on
  Python's path.
- Installed agents extend `BaseInstalledAgent` and run their own
  program inside the sandbox. They are the usual choice.

## Exercises

1. Why does the rule bot's error count come out too high?
2. Was the bot wrong on `slowest-path`, or was the verifier too
   strict? Argue both sides.
3. Why is a deterministic agent like this useful when developing a
   benchmark?
4. What would a real agent's `run` method do that this one does not?
