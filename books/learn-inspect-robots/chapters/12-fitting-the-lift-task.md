# Fitting the Lift Task

Chapter 10 corrected the task name and rate. The other differences
survived the first run. Here are the defaults side by side.

| The embodiment promises | The stock lift task gives |
|---|---|
| Absolute joint targets | Offsets from home, halved |
| Gripper: 1 open, 0 closed | Closes only below zero |
| Seven joint readings | Nine, measured from home |
| Hand pose and gripper | Not reported |
| A camera, `base_rgb` | No camera |
| Termination means success | Only a dropped cube ends it |
| 30 commands a second | 50 a second |

The policy should be able to send the same request to every arm
that promises to understand it. We'll change the task to match the
declarations and give the arm a small subclass to start the
renderer. Statue stays exactly as it was.

This chapter uses Isaac Lab 3.0.0. The small examples with printed
output still run on a laptop. The checks of the arm, the cube and
the camera ran separately in Isaac Sim 6.2.0.

## A package for the task

Put the new task in a small package of your own, called
`nightshift_isaac` here. A module named `lift_cfg`
holds the configuration. The package's `__init__` registers a name
for the task with Gymnasium. A policy can look up that name on a
laptop without loading any simulator code.

The configuration module starts with the parts shared by many tasks.

```{.python .norun}
import isaaclab.sim as sim_utils
from isaaclab.managers import ObservationGroupCfg as ObsGroup
from isaaclab.managers import ObservationTermCfg as ObsTerm
from isaaclab.managers import SceneEntityCfg
from isaaclab.managers import TerminationTermCfg as DoneTerm
from isaaclab.sensors import CameraCfg
from isaaclab.utils import configclass
```

The Franka task is in Lab's collection of contributed tasks. The
test for reaching a goal lives in the core collection. We'll use
both in one configuration.

```{.python .norun}
from isaaclab_tasks.contrib.lift import mdp
from isaaclab_tasks.contrib.lift.config \
    .franka import joint_pos_env_cfg as stock
from isaaclab_tasks.core.lift.mdp import object_reached_goal
```

Each fix below is a small function that takes the configuration and
changes one thing. At the end, one class applies them all.

## Absolute joints

The stock arm action scales each number by a half and adds it to the
home pose. So a policy that sends the home pose, as Statue does,
actually asks for the home pose plus half of it again. On the
fourth joint we sent −2.810 and measured a target of −4.215. A
target is what the controller asks for. A joint may hit its limit
long before it gets there. Give the arm the numbers as they come.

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

Above one half, each finger gets a target of four centimetres.
At or below one half the target is zero. The action has two choices.
The reading can still be halfway between them while the fingers
are moving.

## A camera

The arm needs a view of the whole table. Place the camera above its
centre with the lens pointing down. Lab 3's `CameraCfg` handles the
batch of cameras even when the batch has just one member.

```{.python .norun}
def overhead_camera(cfg):
    cfg.scene.camera = CameraCfg(
        prim_path="{ENV_REGEX_NS}/Camera",
        offset=CameraCfg.OffsetCfg(
            pos=(0.5, 0.0, 1.2), rot=(0.0, 0.7071, 0.0, 0.7071),
            convention="world"),
        data_types=["rgb"], width=224, height=224,
        spawn=sim_utils.PinholeCameraCfg())
```

The position is in metres. In the world convention the camera looks
along its local x axis. A quarter turn about y points it down.
Lab 3 writes a quaternion in `(x, y, z, w)` order. An older example
with `w` first can give a perfectly sharp picture of the wrong thing.

There's another way to get the wrong picture. In a test we moved the
cube by resetting the world. The robot's state changed, yet every
pixel matched the last frame of the previous trial. By default a
reset can move the world without drawing it again. Ask for one
extra render before the policy gets its first look.

```{.python .norun}
def refresh_picture(cfg):
    cfg.num_rerenders_on_reset = 1
```

Now the cube appeared in the new place. We could still see a faint
trace of its old position, so check the first frame as well as the
later ones if the policy relies on sight.

## Readings with the right names

Next, the observations. Three of the readings need small functions of
their own. Each takes the environment and returns a batch, one row per
copy of the world.

The stock task already has a sensor named `ee_frame`, which tracks a
point between the Franka's fingertips relative to the robot's base.
Lab 3 stores many readings in Warp arrays. Their `.torch` view gives
the observation manager a PyTorch tensor on the same device. Both
hand readings have an axis for tracked points. Keep the batch and
take point zero, the one between the fingers.

```{.python .norun}
def read_eef_pos(env):
    data = env.scene["ee_frame"].data
    return data.target_pos_source.torch[:, 0]

def read_eef_quat(env):
    data = env.scene["ee_frame"].data
    return data.target_quat_source.torch[:, 0]
```

The hand quaternion also has `w` last. A policy that expects it first
needs a conversion. Four numbers alone won't tell the compatibility
check which convention the policy learned.

The gripper reading is the average finger opening divided by four
centimetres. Keeping the last dimension gives one number per arm.

```{.python .norun}
def read_gripper(env):
    robot = env.scene["robot"]
    ids, _ = robot.find_joints("panda_finger.*")
    fingers = robot.data.joint_pos.torch[:, ids]
    return fingers.mean(1, keepdim=True) / 0.04
```

Two names pick the seven arm joints and the camera. A helper keeps
each observation term short.

```{.python .norun}
ARM = SceneEntityCfg("robot", joint_names=["panda_joint.*"])
CAM = SceneEntityCfg("camera")
rgb = mdp.image_rgb


def term(func, **params):
    return ObsTerm(func=func, params=params)
```

The joint terms read absolute angles and speeds. Lab 3 calls the
colour image term `image_rgb`. With normalisation off, the adapter
gets the raw pixels it needs.

```{.python .norun}
@configclass
class Readings(ObsGroup):
    joint_pos = term(mdp.joint_pos, asset_cfg=ARM)
    joint_vel = term(mdp.joint_vel, asset_cfg=ARM)
    eef_pos = term(read_eef_pos)
    eef_quat = term(read_eef_quat)
    gripper = term(read_gripper)
    base_rgb = term(rgb, sensor_cfg=CAM, normalize=False)
```

```{.python .norun}
def readings(cfg):
    cfg.observations.policy = Readings()
```

## Success, and only success

This is the fix that matters most. Remove the termination for a
dropped cube, and add one that fires when the cube reaches the goal.
The core lift test passes when the cube is less than two
centimetres from the target point.

```{.python .norun}
def success_ends_it(cfg):
    cfg.terminations.object_dropping = None
    cfg.terminations.success = DoneTerm(
        func=object_reached_goal)
```

The manager skips terms set to `None`. We checked this by placing the
cube below the table in the simulator. The step carried on without a
success. Placing it at the goal in a separate check ended the
episode with reason `success`. These two tests catch opposite
mistakes. A scorer that always returned zero would pass the first.

The world has already reset by the time that successful step returns.
The reason records what ended the trial. The picture can already
show a new cube on the table.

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

The task still acts 50 times a second. What would have happened to
the four-second budget in chapter 10 if we'd kept the plugin's
default rate? We saved it as `default_hz`.

```python
lift.resolve_envelope(default_hz).max_steps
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
         refresh_picture, readings, success_ends_it,
         long_enough]
```

```{.python .norun}
@configclass
class NightshiftLiftCfg(stock.FrankaCubeLiftEnvCfg):
    def __post_init__(self):
        super().__post_init__()
        for fix in FIXES:
            fix(self)
```

The package's `__init__` gives it a Gymnasium name. Both paths
are text. That keeps discovery cheap and lets the plugin start Kit,
the application behind Isaac Sim, before it loads the configuration.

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

## Starting the camera

The camera now has a place in the world. It still needs a renderer.
The plugin starts Kit before it sees our task, so the launcher can't
discover that camera from the configuration. Setting
`ENABLE_CAMERAS=1` alone failed in our Lab 3 run.

Put a small subclass in `franka.py`. It uses the same launcher as
plugin 0.1.1 and asks for cameras explicitly. Its imports stay inside
the method so a laptop can still build the arm.

```python
class CameraArm(IsaacSimEmbodiment):
    def _ensure_app(self):
        if self._app is None:
            import torch
            from isaaclab.app import AppLauncher
            self._torch = torch
            self._app = camera_app(AppLauncher, self)
        return self._app
```

```python
def camera_app(launcher, arm):
    return launcher(headless=arm.headless, device=arm.device,
                    enable_cameras=True).app
```

This is a workaround for one plugin version. It replaces a private
method and keeps the app on the arm itself, outside the plugin's
shared cache. Use exactly one arm in a fresh process. Reuse it for
every trial, then close it. Check this method again if you upgrade
the plugin.

## Promises kept

Give the new arm the fitted task's name and its true rate.

```python
night_arm = CameraArm(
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

That check used invented arrays. The decisive check is a real reset
on the GPU. Run this example in its own process, with the names from
chapter 10 and `CameraArm` from the package.

```{.python .norun}
import nightshift_isaac
with night_arm:
    obs = night_arm.reset(lift.scenes[0], seed=0)
    assert obs.images["base_rgb"].shape == (224, 224, 3)
    (log,) = eval(lift, Statue(), night_arm)
```

The camera showed the table, arm and cube. The five readings had
seven, seven, three, four and one numbers. All five trials used their
200 steps. Statue scored zero again.

One limit remains. The target is a point in empty space, and the
policy sees neither its coordinates nor a marker. Statue doesn't
need the goal. Before testing a policy meant to reach a changing
target, give it the goal too, for instance through the instruction
or an extra declared state field.

## Summary

- Fit the task to the arm's declarations and keep the policy unchanged.
- Use absolute joint targets: scale one, no offset.
- Use the threshold gripper, so 1 opens and 0 closes.
- Start the renderer explicitly and redraw the camera on reset.
- Read Warp arrays through `.torch`. Lab 3 puts `w` last.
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
3. The cube moved but the next trial opened with exactly the last
   picture from the previous trial. Which setting would you check?
4. After the fixes, the cube falls off the table in a trial. How does
   that trial end, and how is it scored?
5. A task declares `max_seconds=6.0`. How many steps is that on the
   new embodiment, and why did the goal timer need changing?
