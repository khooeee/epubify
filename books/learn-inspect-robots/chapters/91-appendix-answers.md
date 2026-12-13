# Appendix B: Exercise Answers {.unnumbered}

Many exercises ask for judgement, so treat these as one good answer,
not the only one.

## Chapter 1 {.unnumbered}

1. A language model is tested on text, and the text is the whole
   world. A robot policy acts through a body in a world, and the same
   policy can behave differently on different bodies. So the body is
   a second input, not a fixed part of the test.
2. The task and the policy once each. The embodiment three times, one
   for each robot.
3. It needs privileged success: the embodiment must know for certain
   that the task is done. A real arm can't know whether the cube is in
   the bowl, so a person or a vision model has to judge instead.
4. The cube was about one unit away. At most a tenth of a unit per
   step, the dot needed about ten steps to get there.

## Chapter 2 {.unnumbered}

1. Yes. `eval`'s seed defaults to 0, so both runs used the same trial
   seeds. If they differ, something else changed, such as an unseeded
   random policy, the code or a package version. The two logs' specs
   will show which.
2. In a deterministic simulator, replaying the same seed replays the
   same trial, so extra epochs would tell you nothing new. Mixing in
   the epoch gives fresh layouts that are still reproducible.
3. 60 seconds at 15 commands a second is 900 steps.
4. That the task barely tells a good policy from a random one. It is
   too easy, or its scorer too generous, to measure much. Fix the
   task before reading anything into 0.95.
5. In all four of its epochs, the cube happened to land within nine
   steps of the dot. With only four epochs, that is probably luck,
   not something special about the scene.

## Chapter 3 {.unnumbered}

1. The numbers can mean different things. One arm may take joint
   angles and the other a hand pose, or the frames and rotation
   conventions may differ. The check compares meanings, not just
   shapes.
2. A policy may never use the gripper, so a mismatch there can still
   give a meaningful trial. If the control modes differ, every number
   of every action is misread, and no trial means anything.
3. You can write the benchmark and check every pairing on a laptop,
   and catch mistakes before spending time on a GPU machine.
4. `remap={"wrist_rgb": "hand_cam"}`: the policy's name, then the
   embodiment's.

## Chapter 4 {.unnumbered}

1. In 0.2 seconds the arm wants four commands, so a chunk of at least
   four actions. A few more gives a margin for slow answers.
2. On a real arm the world surprises you. The cube slips, a joint
   falls short, someone bumps the table. A fresh plan sees what
   actually happened. In CubePick, nothing ever surprises the policy.
3. In the trial's events in the record. The approval event keeps the
   action before and after the guard changed it.
4. A guard that crashed can no longer vouch for any action. Carrying
   on would mean running unguarded, so the safe choice is to stop and
   let a person look.

## Chapter 5 {.unnumbered}

1. Its energy would last longer, about fifteen plans instead of five,
   and its steps would shrink more slowly. It would reach the farther
   cubes, give up less often, and score higher.
2. With a terminal action, the empty chunk means "stop now", for a
   stated reason. Without one, the policy has asked for nothing and
   said nothing. The loop can neither go on nor end meaningfully, so
   it's treated as a policy error.
3. How many trials errored, because errored trials are left out of
   the metric. Also how many trials there were, how a weak baseline
   scores, and how each trial ended.
4. In the policy. Image size is a fact about one model. The
   embodiment sends raw frames, so every policy can use them.

## Chapter 6 {.unnumbered}

1. The record is the evidence, and it can be scored again later from
   the log. A live simulator has moved on, and a real robot can't be
   replayed.
2. It ended every trial itself, by giving up or saying it was done,
   but never reached the cube. Perhaps it gave up at once.
3. `max` takes each scene's best epoch. A policy that succeeds once in
   ten tries looks as good as one that always succeeds, which is
   misleading when reliability is what you are ranking.
4. Abstain. There's no evidence either way. A 0 would record a failure
   that may not have happened, and drag the metric down. Abstentions
   are counted, so they stay visible.

## Chapter 7 {.unnumbered}

1. A night of robot time is too expensive to lose to a bug in a
   scorer. With the log and records on disk, the trials can be scored
   again once the scorer is fixed.
2. The log is evidence of what happened and what was first decided.
   Editing it destroys that. An annotation keeps the original and adds
   who changed the verdict, when and why, and `score` recomputes the
   results.
3. A decorator registers only in the process that runs it. The
   command line is a different process, which finds components through
   the entry points of installed packages.
4. The real robot's settings and the simulator's, which lives in
   `[sim_embodiment.args]`. Keeping them apart means a serial port
   never reaches the simulator, and a simulator setting never reaches
   the real arm, so `--sim` is safe to flip.

## Chapter 8 {.unnumbered}

1. Isaac Sim requires an NVIDIA RTX GPU and a supported Linux or
   Windows installation. A MacBook lacks that GPU.
2. The cube falling off the table terminates the episode. The
   five-second limit truncates it.
3. 120 divided by 4 is 30 actions per second.
4. Isaac Lab resets that copy of the world inside the step, so the
   observation that comes back is the first one of the next episode.

## Chapter 9 {.unnumbered}

1. There is no server between them. The plugin imports Isaac Lab and
   starts the simulator inside its own Python process.
2. You can write the benchmark, pair it with a policy and run the
   check without a GPU, and only use the GPU machine for real runs.
3. The stock lift only needs physics. A camera also needs rendering
   enabled when Kit starts. Plugin 0.1.1 launches before it sees the
   task, so the camera subclass passes `enable_cameras=True`.
4. Anyone who can reach that port can read every log, including
   configurations and any camera frames that were kept.

## Chapter 10 {.unnumbered}

1. Seven numbers are joint targets, one per joint. The eighth is the
   gripper.
2. Check what ended the episode. Statue keeps asking for home, so
   a win is suspicious. A dropped cube counts as success on the
   stock task with plugin 0.1.1.
3. The setting arrives as text, not a list of camera tuples, so the
   embodiment fails to build. Lists can only be set from Python.
4. The declarations are fixed values written in the adapter. The
   task's real observations exist only once Isaac Lab builds the
   environment, at the first reset, and nothing compares the two.

## Chapter 11 {.unnumbered}

1. The plugin starts Kit before it asks Lab for the task's
   configuration. There is no scene to inspect at launch.
2. The adapter finds each reading by name. One joined tensor has no
   names, so nothing matches, and every reading is dropped.
3. The check compares declarations, and the embodiment declares
   `eef_pos`. But the stock task doesn't provide it, so the adapter
   drops it without a word, and the policy finds it missing at its
   first step.
4. A still policy never ends the episode, so it never scores. A
   flailing one can knock the cube off the table, which terminates
   the episode, and plugin 0.1.1 counts any termination as success.

## Chapter 12 {.unnumbered}

1. A policy should mean the same thing on every embodiment, including
   a real arm, which takes absolute joint angles. Fix the task once,
   and every policy works with it unchanged.
2. The home pose plus half of it again, one and a half times home.
   Several joints would be sent past their limits.
3. Check `num_rerenders_on_reset`. At zero the new state can arrive
   with the previous picture. Request a render after reset and
   compare the cube's position in the two frames.
4. Nothing terminates, so the trial runs until its budget is used up,
   and ends with no success. `success_at_end` scores it 0.
5. Six seconds at 50 a second is 300 steps. The stock goal is redrawn
   every five seconds, so the target would have moved after 250
   steps, in the middle of the trial.

## Chapter 13 {.unnumbered}

1. With bounds but no `max_step`, the guard allows 5% of the range
   per step. For the first joint that is nearly 0.3 radians every
   fiftieth of a second, many times faster than the real arm can
   move.
2. The gripper is either open or shut. Limiting its step would only
   delay a close by several steps, and a half-closed command means
   nothing.
3. The decorator registers the name only in the process that runs the
   script. `inspect-robots run` is another process. It needs an entry
   point in an installed package.
4. A policy that requires one of the two names fails the compatibility
   check on the other embodiment. The simulated embodiment should use
   the real one's names, or each run needs a `remap`.

## Chapter 14 {.unnumbered}

1. A longer budget makes the task easier, so scores from before and
   after mean different things. A new version keeps them from being
   pooled.
2. The embodiment was given by name, so the first task closed it,
   which shut down Isaac Sim. Kit may have ended the process before
   the second task started. Run the tasks from Python with one embodiment
   you own, or one process per task.
3. Different seeds put the cubes in different places, so part of the
   difference in score may come from easier or harder layouts, not the
   policies.
4. Put the cube at the goal and check for success. Drop it below
   the table and check for no success. A scorer stuck at zero would
   pass only the second test.
