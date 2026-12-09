# Appendix B: Exercise Answers {.unnumbered}

Many exercises ask for judgment, so treat these as one good answer,
not the only one.

## Chapter 1 {.unnumbered}

1. So that a change in score comes from the agent, not from the
   sandbox. If trials started differently, two runs could not be
   compared.
2. The task passes without any work, so the verifier accepts the
   starting state. The task is broken and measures nothing.
3. A trial is one attempt by one agent at one task. A job is a batch
   of trials, across tasks, agents and samples, with combined results.
4. The trajectory shows how the agent behaved, good or bad. That is
   what a model learns from. The reward alone says only how it ended.

## Chapter 2 {.unnumbered}

1. The test compares the whole file with the expected answer. A reply
   such as "There are 21 errors" would fail, so the instruction states
   the exact format.
2. Any two of: the solution is wrong or not executable, the expected
   answer is wrong, the test reads the wrong path, or the sandbox lacks
   a tool the solution needs.
3. `environment/` is built into the sandbox the agent sees. `tests/`
   arrives only after the agent finishes. The agent needs the log, and
   must not see the answer.
4. It forgives a trailing newline or padding, such as the spaces some
   versions of `wc` print. That is fair: whitespace is not part of the
   answer the instruction asked for.

## Chapter 3 {.unnumbered}

1. A job can run the same task many times, for several samples or
   agents. The suffix keeps their folders apart.
2. The exceptions. Look at `exception_info` in the failing trials'
   `result.json`. If the errors come from the sandbox or the API, the
   mean says little about the agent.
3. Compare the two lock files. If a task's digest differs, the task
   changed between runs. If not, the difference came from the agent.
4. In the trial's `verifier/test-stdout.txt`.

## Chapter 4 {.unnumbered}

1. Each build installs whatever version is newest that day. A new
   release can change behavior or break the task, so the benchmark
   changes without anyone touching it. Pin versions.
2. When the task needs a few known hosts, such as a package index or
   an API the task is about, but nothing else.
3. Search tools run outside the sandbox, so the network rules do not
   stop them. The agent could look up the answer.
4. Differences between the two: processor architecture, CPU and
   memory limits, network support, and build times against timeouts.
   Start with the trial's exception and logs.

## Chapter 5 {.unnumbered}

1. A missing reward usually means the verifier broke, not the agent.
   Calling it zero would blame the agent and hide the broken grader.
2. A full point. The grader splits the answer on whitespace, so the
   blank line disappears, and both the path and the number match.
3. `reward` 0.5 and `score` 0.5. Each name is averaged over both
   tasks, and a missing name counts as 0. Two passing tasks look like
   two half failures.
4. The score would depend on a website. If it is down or its content
   changes, the same attempt gets a different grade. Bake test data
   into the task.

## Chapter 6 {.unnumbered}

1. Every task should score 0 with nop. Running it across the dataset
   finds tasks that pass without any work, all at once.
2. A manifest. It refers to the original tasks instead of copying
   them, so a fix lands in both. `harbor sync` updates the digests.
3. The benchmark is saturated. It can no longer tell strong agents
   apart, and their differences are mostly noise. It may also have
   leaked into training data.
4. Trials run in parallel, in any order, in separate sandboxes, and
   can be filtered with `-i`. A task cannot count on another having
   run.

## Chapter 7 {.unnumbered}

1. The agent can solve many tasks, but not reliably. Its skill is
   there; its consistency is not.
2. A timeout says something about the agent: it was too slow.
   Retrying would give it extra time and inflate its score.
3. Results depend on the number of samples. With fewer, scores are
   noisier, and pass@k changes meaning with k. Without it, two scores
   cannot be compared.
4. Sixty-four sandboxes competed for one laptop's CPU and memory.
   Everything slowed down until tasks ran past their timeouts. Use
   fewer at once, or a cloud sandbox.

## Chapter 8 {.unnumbered}

1. Terminus 2 works the same way with any model, so a difference in
   score comes from the model. Claude Code is built for Anthropic's
   models.
2. Agents differ in prompts, tools, context handling and turn limits.
   The harness around a model matters nearly as much as the model.
3. That the agent understood the task, its tools worked, nothing
   failed for reasons outside the agent, the verifier judged fairly,
   and nothing looks like a shortcut.
4. Probably A: a 0.02 gap may be noise. You would want the number of
   samples, the spread, and which tasks B solved that A did not.

## Chapter 9 {.unnumbered}

1. The pattern matches any three-digit number starting with 5
   between spaces, including response sizes such as 563.
2. Against the bot: the instruction asked for one decimal place, and
   following a format is part of the job. Against the verifier: the
   number is correct, and a person would accept it.
3. It behaves the same every run and costs nothing. Its scores test
   the tasks, verifiers and metrics, not the agent.
4. Send the instruction to a model, run the commands it suggests,
   show it the output, and repeat until it is done. Then record tokens,
   cost and the trajectory.

## Chapter 10 {.unnumbered}

1. Tampering. It interferes with the grading itself.
2. A normal user can still change everything it may write: its
   working folder, the answer, files the test reads, and processes
   that outlive the agent. The test still runs in that sandbox.
3. The database runs in the agent's sandbox, which is gone by the
   time the separate verifier starts. The task would have to save the
   database's state to files, or use a shared verifier.
4. Read the trajectory before trusting the score. Check whether the
   agent touched tests, tools or answer files.

## Chapter 11 {.unnumbered}

1. It judges the same attempts again, at no cost and with no new
   randomness. Only the judgment changes, so the scores compare.
2. Artifacts are the only files saved from the agent's sandbox.
   Anything else is gone, so the new verifier would find nothing.
3. When the format matters, for example because another program
   reads the output. Or when the looser check would also accept wrong
   answers. A change to published scores also needs a new version.
4. In an evaluation, a hack spoils one score. In training, the hack
   is rewarded, and the model learns to do it more.

## Chapter 12 {.unnumbered}

1. So that a version never changes after people have run it. The
   same name and version always mean the same tasks.
2. Anyone can check how the score was earned, and spot errors or
   shortcuts. A bare number has to be taken on trust.
3. A branch moves, and the tasks move with it. Results would not be
   reproducible.
4. If a model can recite the marker, it saw the benchmark's files
   during training, so its score is suspect.

## Chapter 13 {.unnumbered}

1. The original was written for a chatbot shown the log. An agent
   needs to know where the log is, and where and how to write its
   answer.
2. In the source's answer, in the adapter's template or formatting,
   in a solution that relied on the original setup, or in a sandbox
   that lacks a tool.
3. A different prompt, a missing tool or network access, a stricter
   verifier, tighter timeouts, or simply noise from too few samples.
4. Then fixes live in the adapter, not in hand edits. Anyone can
   check that the tasks match the source, and a new release of the
   source can be converted again.

## Chapter 14 {.unnumbered}

1. It tests continuity. The agent must remember the log from the
   first step, or find its way from what the sandbox holds.
2. 0.5 with the mean, 0 with the final strategy.
3. When later steps do not depend on earlier ones, and you want to
   measure every step even after a failure.
4. Put a new file in the step's `workdir/`, such as a second log, or
   a `setup.sh` that appends fresh errors to `/app/access.log` before
   the step starts.
