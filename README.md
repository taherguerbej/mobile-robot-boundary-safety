# Boundary Hole Detection and Safety Control for a Mobile Robot

A skid-drive mobile robot patrols a bounded area in simulation and must stop before holes and cliff-like edges. A LiDAR-based safety supervisor runs beside the patrol controller, SLAM builds the map, and a small toolchain turns a recorded boundary into a clean patrol path.

PFR project (SIGMA Clermont), by Mohamed Taher Guerbej and Mohamed Ali Jomaa Ghouil. Built with ROS 2 Humble and Gazebo (`ros_gz`).

- Project report: [`docs/PFR_Report.pdf`](docs/PFR_Report.pdf)
- SLAM annex: [`docs/SLAM_Annex.pdf`](docs/SLAM_Annex.pdf)

## Demo video

[![Demo video: SLAM mapping, boundary recording, patrol and hole detection](docs/pfr_demo_thumbnail.jpg)](docs/PFR_demo.mp4)

Screen recording (5 min 42 s): mapping with SLAM, recording the boundary, patrolling, and the safety supervisor stopping the robot at each hole. Click the image to open the video; if your browser does not play it, use **Download raw file**.

## How it works

**Detection is separate from actuation.** The patrol node is the only node that publishes velocity commands (`/skid_drive/cmd_vel`). The hole detector never drives the robot. It publishes a Boolean on `/patrol/enable`, and the patrol node stops as soon as that signal is false.

**Hole detection** (`boundary_hole_detector.py`) looks at a narrow LiDAR window in front of the robot. Each ray is classed as a valid return or a no-hit. A hole is declared when the share of no-hits passes a threshold over several consecutive scans.

**Safety state machine:**

| State | Behaviour |
|---|---|
| `RUNNING` | Normal patrol. Hole detection is active. |
| `FREEZE` | A hole was confirmed. The patrol is disabled for a fixed time. |
| `COOLDOWN` | Motion resumes while hole detection stays paused for a short time. |
| `STOPPED` | Reached after repeated holes. Motion stays disabled for good. |

**Mapping and boundary refinement:**
- `slam_toolbox` builds the occupancy grid.
- The boundary recorded while driving is saved as CSV.
- The CSV is then cleaned, ordered, interpolated and smoothed (`tools/boundary_refinement/`).
- The report also covers the limits of Nav2 for this task, and how the patrol strategy was adapted (circular patrol) after the first results.

## Repository layout

```
src/                              ROS 2 packages
  mobile_robot_bringup/           launch files, bridge, SLAM, Nav2 and RViz configs
  mobile_robot_control/           patrol nodes, boundary hole detector, teleop
  mobile_robot_description/       skid-drive robot model (SDF/URDF)
  mobile_robot_gazebo/            simulated world
  mobile_robot_mapping_autonomy/  mapping node and map visualisation
  mobile_robot_processing/        LiDAR to point cloud
tools/boundary_refinement/        scripts that clean and smooth the recorded boundary
maps/                             SLAM maps and boundary CSV files
docs/                             report, SLAM annex and TF tree
```

## Running it

Requirements: Ubuntu 22.04, ROS 2 Humble, Gazebo with `ros_gz`, and `slam_toolbox`.

```bash
mkdir -p ~/pfr_ws && cd ~/pfr_ws
git clone <this repository> .
colcon build --symlink-install
source install/setup.bash

# Terminal 1: robot, world, bridge and RViz
ros2 launch mobile_robot_bringup skid_drive.launch.py

# Terminal 2: patrol
ros2 run mobile_robot_control patrol_node

# Terminal 3: safety supervisor
ros2 run mobile_robot_control boundary_hole_detector
```

Map and CSV paths in the configs and tools are relative to the repository root (`maps/...`). Run from there, or pass your own path as a parameter.
