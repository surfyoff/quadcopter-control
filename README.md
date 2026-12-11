# quadcopter-control

A ROS 2 (Python / `rclpy`) controller for a simulated quadcopter in Gazebo.
The goal is to make the drone **hold a target altitude with a PID controller**
and later **avoid obstacles** using range sensors.

The simulation uses the `X3` quadcopter from Gazebo's
`multicopter_velocity_control.sdf` example world. That world already
includes a velocity controller, so this project sends velocity commands
(`Twist`) and does not set motor speeds directly.

> **Status:** early development. The node reads the drone's altitude from
> odometry and sends vertical velocity commands at 10 Hz. PID altitude
> hold and obstacle avoidance are not implemented yet (see [Roadmap](#roadmap)).

---

## Requirements

- Ubuntu with **ROS 2 Lyrical**
- **Gazebo** (the `gz` vendor packages that ship with ROS 2)
- `ros_gz_bridge`
- Python 3

Source ROS 2 in every terminal you open:

```bash
source /opt/ros/lyrical/setup.bash
```

---

## Running

You need three terminals for now. Later, one launch file should start
everything (see [Roadmap](#roadmap)).

**1. Start the simulation**

```bash
gz sim -r multicopter_velocity_control.sdf
```

`-r` starts the simulation running instead of paused.

**2. Bridge Gazebo topics to ROS 2**

```bash
ros2 run ros_gz_bridge parameter_bridge \
  /model/x3/odometry@nav_msgs/msg/Odometry[gz.msgs.Odometry \
  /X3/gazebo/command/twist@geometry_msgs/msg/Twist]gz.msgs.Twist
```

Bridge argument syntax: `TOPIC@ROS_TYPE<dir>GZ_TYPE`, where `<dir>` is

| Symbol | Direction        |
|--------|------------------|
| `[`    | Gazebo → ROS 2   |
| `]`    | ROS 2 → Gazebo   |
| `@`    | both directions  |

> Topic names are case-sensitive. Odometry is published on `/model/x3/...`
> (lowercase), but the velocity controller listens on `/X3/...` (uppercase).

**3. Run the controller**

```bash
python3 controller.py
```

Expected output:

```
[INFO] [quadcopter_controller]: Quadcopter controller node has been started.
[INFO] [quadcopter_controller]: Current altitude: 0.05 m
...
```

---

## Topics

| ROS 2 topic                 | Type                      | Direction       | Purpose                                   |
|-----------------------------|---------------------------|-----------------|-------------------------------------------|
| `/model/x3/odometry`        | `nav_msgs/msg/Odometry`   | Gazebo → ROS 2  | Drone position, orientation and velocity  |
| `/X3/gazebo/command/twist`  | `geometry_msgs/msg/Twist` | ROS 2 → Gazebo  | Velocity commands (body frame)            |

Manual test from the command line (makes the drone climb slowly):

```bash
ros2 topic pub --once /X3/gazebo/command/twist geometry_msgs/msg/Twist \
  "{linear: {x: 0.0, y: 0.0, z: 0.5}, angular: {z: 0.0}}"
```

Publish an all-zero `Twist` to make it hover.

---

## How the code works

[`controller.py`](controller.py) creates a ROS 2 node named
`quadcopter_controller` that does two things:

- **Sense:** it subscribes to `/model/x3/odometry`. On every odometry
  message it reads `msg.pose.pose.position.z` (the altitude, in metres,
  in the world frame) and logs it.
- **Act:** a timer fires every 0.1 s (10 Hz) and publishes a `Twist` on
  `/X3/gazebo/command/twist` with a fixed vertical velocity
  (`linear.z = 0.5` m/s), so for now the drone climbs steadily.

`rclpy.spin()` keeps the node alive and runs the subscription and timer
callbacks as events arrive.

---

## Roadmap

**Done**

- [x] Minimal `rclpy` node
- [x] Subscribe to odometry and read altitude
- [x] Publish velocity commands to `/X3/gazebo/command/twist` from a timer

**Foundation (next)**

- [ ] Rewrite the node as a class (`QuadController(Node)`) that stores
      state in `self`, waits for odometry before commanding, and sends a
      hover command on shutdown
- [ ] Put the PID controller in its own ROS-free module (`pid.py`) with
      unit tests
- [ ] Turn the project into an `ament_python` package built with `colcon`
- [ ] Add a launch file that starts Gazebo, the bridge (from
      `config/bridge.yaml`) and the controller with a single command
- [ ] Expose target altitude, gains, loop rate and velocity limits as
      ROS parameters (`config/params.yaml`)

**Control**

- [ ] PID altitude hold: P first, then D (using odometry's vertical
      velocity), then I with anti-windup; clamp the output
- [ ] Record runs with `ros2 bag`, plot target vs. altitude and tune the gains
- [ ] Horizontal control: fly to an (x, y) waypoint while holding altitude

**Obstacle avoidance**

- [ ] Copy the world into `worlds/`, add a lidar to the X3 and a few
      obstacles, and bridge `LaserScan`
- [ ] Reactive avoidance (stop or sidestep when an obstacle is close)
- [ ] Potential-field avoidance (blend "go to goal" with "move away from
      obstacles")

---

## Troubleshooting

- **The node starts but prints no altitude.** The bridge is probably not
  running. Check with `ros2 topic list` and `ros2 topic echo /model/x3/odometry`.
- **Commands have no effect.** Check the topic's capitalisation (`/X3/...`)
  and that the simulation is not paused.
- **Check what Gazebo itself publishes:** `gz topic -l`.
