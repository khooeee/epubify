# Fitting the Lift Task

The last two chapters found a gap between what the `isaacsim`
embodiment promises and what the stock lift task delivers. Here it is
in one place:

| The embodiment promises | The stock lift task gives |
|---|---|
| Absolute joint targets | Offsets from home, halved |
| Gripper: 1 open, 0 closed | Closes only below zero |
| Seven joint readings | Nine, measured from home |
| Hand pose and gripper | Not reported |
| A camera, `base_rgb` | No camera |
| Termination means success | Only a dropped cube ends it |
| 30 commands a second | 50 a second |

Each row is a way for an evaluation to be quietly wrong. This chapter
closes every one of them, in the task's configuration, and leaves the
policy and the adapter alone. That is the right place for the fixes.
A policy shouldn't know which simulator it's in, and the adapter is
shared by everyone who installs it. The task is yours.

Most of the code in this chapter imports Isaac Lab, so it runs only on
the GPU machine. It was checked against the Isaac Lab 2.3.2 source,
not run. The parts that run without Isaac are shown with their
output.

## A package for the task

Put the new task in a small package of your own, called
`nightshift_isaac` here. It has two parts. A module named `lift_cfg`
holds the configuration, and imports Isaac Lab, so it can only be
loaded after the simulator has started. The package's `__init__`
registers a name for the task, and imports nothing heavy, so it can
be loaded at any time.

The configuration module starts with its imports:

```{.python .norun}
import isaaclab.sim as sim_utils
from isaaclab.managers import ObservationGroupCfg as ObsGroup
from isaaclab.managers import ObservationTermCfg as ObsTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.managers import TerminationTermCfg as DoneTerm
from isaaclab.sensors import TiledCameraCfg
from isaaclab.utils import configclass
```

Then the lift task's own building blocks. Its `mdp` module holds
Isaac Lab's standard terms plus a few written for lifting, and
`joint_pos_env_cfg` holds the Franka version of the task:

```{.python .norun}
from isaaclab_tasks.manager_based.manipulation.lift import mdp
from isaaclab_tasks.manager_based.manipulation.lift.config \
    .franka import joint_pos_env_cfg as stock
```

Each fix below is a small function that takes the configuration and
changes one thing. At the end, one class applies them all.

## Absolute joints

The stock arm action scales each number by a half and adds it to the
home pose. So a policy that sends the home pose, as Statue does,
actually asks for the home pose plus half of it again. Replace the
action term with one that uses the numbers as they come:

```{.python .norun}
def absolute_arm(cfg):
    cfg.actions.arm_action = mdp.JointPositionActionCfg(
        asset_name="robot", joint_names=["panda_joint.*"],
        scale=1.0, use_default_offset=False)
```

With a scale of one and no offset, the number sent for each joint is
the angle that joint is asked to reach.

## A gripper that agrees

The stock gripper term closes when its number is negative and opens
otherwise. A policy that sends 0 to close, which is what the
embodiment's gripper reading suggests, would never close the fingers.
Isaac Lab has a second binary gripper term that compares against a
threshold. Use it, with the threshold halfway:

```{.python .norun}
def open_means_one(cfg):
    cfg.actions.gripper_action = (
        mdp.AbsBinaryJointPositionActionCfg(
            asset_name="robot", joint_names=["panda_finger.*"],
            open_command_expr={"panda_finger_.*": 0.04},
            close_command_expr={"panda_finger_.*": 0.0},
            threshold=0.5))
```

Above one half, each finger moves to 4 centimetres open. At or below,
both close. Now 1 means open and 0 means closed, for actions and
readings alike.

## A camera

Isaac Lab's tiled camera renders many cameras in one pass, which makes
it the cheap choice. Place one over the table, looking straight down,
at the size the embodiment declared:

```{.python .norun}
def overhead_camera(cfg):
    cfg.scene.camera = TiledCameraCfg(
        prim_path="{ENV_REGEX_NS}/Camera",
        offset=TiledCameraCfg.OffsetCfg(
            pos=(0.5, 0.0, 1.2), rot=(0.7071, 0.0, 0.7071, 0.0),
            convention="world"),
        data_types=["rgb"], width=224, height=224,
        spawn=sim_utils.PinholeCameraCfg())
```

The position is in metres, above the middle of the table. The
rotation is a quaternion, written with its `w` part first as Isaac
Lab does, and it turns the camera from looking along the floor to
looking down. Remember that a camera only works when the simulator is
launched with cameras on, so set `ENABLE_CAMERAS=1` for every run of
this task.

## Readings with the right names

Next, the observations. Three of the readings need small functions of
their own. Each takes the environment and returns a batch, one row per
copy of the world.

The stock task already has a sensor named `ee_frame`, which tracks a
point between the Franka's fingertips relative to the robot's base.
That is the frame the embodiment declares, so the hand's position and
orientation are one line each:

```{.python .norun}
def read_eef_pos(env):
    return env.scene["ee_frame"].data.target_pos_source[:, 0]

def read_eef_quat(env):
    return env.scene["ee_frame"].data.target_quat_source[:, 0]
```

The gripper reading is the average finger opening, divided by the
fully open width, so it runs from 0 for closed to 1 for open:

```{.python .norun}
def read_gripper(env):
    robot = env.scene["robot"]
    ids, _ = robot.find_joints("panda_finger.*")
    width = robot.data.joint_pos[:, ids].mean(1, keepdim=True)
    return width / 0.04
```

Now a new `policy` group, with one term for each name the embodiment
looks for. A short helper keeps each term on one line:

```{.python .norun}
ARM = SceneEntityCfg("robot", joint_names=["panda_joint.*"])
CAM = SceneEntityCfg("camera")


def term(func, **params):
    return ObsTerm(func=func, params=params)
```

The joint terms read absolute angles, for the seven arm joints only.
The camera term hands over the raw picture, as chapter 11 asked:

```{.python .norun}
@configclass
class Readings(ObsGroup):
    joint_pos = term(mdp.joint_pos, asset_cfg=ARM)
    joint_vel = term(mdp.joint_vel, asset_cfg=ARM)
    eef_pos = term(read_eef_pos)
    eef_quat = term(read_eef_quat)
    gripper = term(read_gripper)
    base_rgb = term(mdp.image, sensor_cfg=CAM, normalize=False)
```

```{.python .norun}
def readings(cfg):
    cfg.observations.policy = Readings()
```

## Success, and only success

This is the fix that matters most. Remove the termination for a
dropped cube, and add one that fires when the cube reaches the goal.
The lift task's `mdp` module already has that test: it is true when
the cube is within 2 centimetres of the target point:

```{.python .norun}
def success_ends_it(cfg):
    cfg.terminations.object_dropping = None
    cfg.terminations.success = DoneTerm(
        func=mdp.object_reached_goal)
```

Setting a term to `None` removes it; Isaac Lab's managers skip it.
Now the task terminates for exactly one reason, and plugin 0.1.1's
rule, that termination means success, is true. It will stay true
under the plugin's newer rule too, with `terminated_implies_success`
switched on. A dropped cube now lies on the floor until the budget
runs out, and the trial fails, as it should.

When the cube does reach the goal, Isaac Lab resets the world inside
that same step, as chapter 8 warned. The trial ends there, with the
reason `success`, so `success_at_end` is right. Only a scorer that
judged the last picture would be fooled.

## Time

Two clocks remain. The stock episode is truncated after five seconds,
and its goal point is redrawn every five seconds. Inspect Robots
should own the budget, so push both far out of the way:

```{.python .norun}
def long_enough(cfg):
    cfg.episode_length_s = 30.0
    goal = cfg.commands.object_pose
    goal.resampling_time_range = (30.0, 30.0)
```

The rate is not changed in the task. The task acts 50 times a second,
so the embodiment should say so. Here is what the wrong declaration
does to the four-second budget of chapter 10:

```python
lift.resolve_envelope(arm.info.control_hz).max_steps
```

At the declared 30 commands a second, four seconds become 120 steps.
But each step is a fiftieth of a second, so the trial would end after
2.4 seconds of simulated time. Declare the true rate instead:

```python
lift.resolve_envelope(50.0).max_steps
```

## The new task

One class applies all the fixes, after the stock configuration has
set itself up:

```{.python .norun}
FIXES = [absolute_arm, open_means_one, overhead_camera,
         readings, success_ends_it, long_enough]
```

```{.python .norun}
@configclass
class NightshiftLiftCfg(stock.FrankaCubeLiftEnvCfg):
    def __post_init__(self):
        super().__post_init__()
        for fix in FIXES:
            fix(self)
```

The package's `__init__` gives it a Gymnasium name. The entry point
and the configuration are written as text, so nothing is imported
until Isaac Lab asks for it, after the simulator is up. That means
the registration itself runs anywhere:

```python
import gymnasium as gym

gym.register(
    id="Nightshift-Lift-Franka-v0",
    entry_point="isaaclab.envs:ManagerBasedRLEnv",
    kwargs={"env_cfg_entry_point":
            "nightshift_isaac.lift_cfg:NightshiftLiftCfg"},
    disable_env_checker=True)
```

```python
gym.spec("Nightshift-Lift-Franka-v0").entry_point
```

## Promises kept

Point the embodiment at the new name, with the true rate:

```python
night_arm = IsaacSimEmbodiment(
    task_id="Nightshift-Lift-Franka-v0", control_hz=50.0)
```

Then feed the adapter a group shaped like what the new task returns,
to see that every promise now finds its reading:

```python
fixed = {"joint_pos": np.zeros((1, 7)),
         "joint_vel": np.zeros((1, 7)),
         "eef_pos": np.zeros((1, 3)),
         "eef_quat": np.zeros((1, 4)),
         "gripper": np.ones((1, 1)),
         "base_rgb": np.zeros((1, 224, 224, 3), np.uint8)}
obs = night_arm._to_observation({"policy": fixed}, None)
sorted(obs.state), sorted(obs.images)
```

All five readings and the camera arrive, in the declared shapes. On
the GPU machine, the run is what it was in chapter 10, with the new
embodiment, the package imported first, and cameras on:

```{.python .norun}
import nightshift_isaac  # registers the task's name
(log,) = eval(lift, Statue(), night_arm)
night_arm.close()
```

The command line can't import `nightshift_isaac` for you, and its
`-E` pairs can't fill in everything a real arm needs. The next
chapter fixes both, with a plugin.

## Summary

- Fix mismatches in the task's configuration, not in the policy or
  the adapter.
- Use absolute joint targets: scale one, no offset.
- Use the threshold gripper, so 1 opens and 0 closes.
- Add a tiled camera, and run with `ENABLE_CAMERAS=1`.
- Give the `policy` group one term per declared name, with raw
  pictures and readings in the embodiment's frame and units.
- Make termination mean success: remove `object_dropping`, add
  `object_reached_goal`.
- Let Inspect Robots own time: lengthen Isaac's episode and goal
  timer, and declare the true 50 commands a second.

## Exercises

1. Why fix the task, rather than teach the policy about Isaac Lab's
   offsets?
2. With the stock arm action, Statue sends the home pose. What does
   the arm actually try to reach?
3. Why must the gym registration name its configuration as text,
   rather than importing the class?
4. After the fixes, the cube falls off the table in a trial. How does
   that trial end, and how is it scored?
5. A task declares `max_seconds=6.0`. How many steps is that on the
   new embodiment, and why did the goal timer need changing?
