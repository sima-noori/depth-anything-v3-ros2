# Depth Anything V3 with ROS 2 and OpenVINO

Real-time monocular depth estimation using Depth Anything V3 Small, OpenVINO CPU inference and ROS 2 Jazzy, with RGB-colored 3D point cloud generation.

## Overview

This project receives images from a USB camera, estimates relative depth using a Depth Anything V3 ONNX model accelerated by OpenVINO, and publishes the resulting depth map as a ROS 2 image topic.

The RGB image and estimated depth map are also used to generate a colored PointCloud2 message, which can be visualized in RViz.

## Features

- USB camera image acquisition
- Monocular depth estimation with Depth Anything V3
- CPU inference using OpenVINO
- ROS 2 image topic publishing
- RGB-colored PointCloud2 generation
- Live camera and depth map visualization
- RViz-compatible point cloud output

## System Architecture

```text
USB Camera
    |
    v
Camera Publisher
    |
    | /camera/image_raw
    v
Depth Anything V3 + OpenVINO
    |
    | /depth/image_openvino
    v
Depth Map
    |
    +----------------------+
    |                      |
    v                      v
Live Viewer          Point Cloud Generator
                           |
                           | /depth/points
                           v
                         RViz

```
## Requirements

- Ubuntu 24.04
- ROS 2 Jazzy
- Python 3
- OpenVINO
- OpenCV
- NumPy
- USB camera

## Repository Structure

```text
depth-anything-v3-ros2/
├── camera/
│   └── camera_publisher.py
├── depth_anything_v3_cpu/
│   ├── depth_anything_v3_cpu/
│   │   ├── __init__.py
│   │   └── depth_node_openvino.py
│   ├── resource/
│   ├── package.xml
│   ├── requirements.txt
│   ├── setup.cfg
│   └── setup.py
├── models/
├── pointcloud/
│   ├── depth_to_cloud.py
│   └── live_viewer.py
├── .gitignore
└── README.md
```
## Installation

### 1. Source ROS 2

`source /opt/ros/jazzy/setup.bash`

### 2. Install ROS dependencies

`sudo apt install ros-jazzy-cv-bridge ros-jazzy-sensor-msgs-py`
### 3. Download the model

Place the `DA3-SMALL.onnx` model file in the `models/` directory.

The model file is not included in this repository.
### 4. Build the ROS 2 package

```bash
cd ~/depth-anything-v3-ros2
colcon build --packages-select depth_anything_v3_cpu
source install/setup.bash
```
## Running the project

Run each component in a separate terminal.

### 1. Camera publisher

```bash
source /opt/ros/jazzy/setup.bash
cd ~/depth-anything-v3-ros2
python3 camera/camera_publisher.py
```
### 2. Depth estimation node

```bash
source /opt/ros/jazzy/setup.bash
source ~/openvino_test/bin/activate
cd ~/depth-anything-v3-ros2
source install/setup.bash
PYTHONPATH="$HOME/openvino_test/lib/python3.12/site-packages:$PYTHONPATH" ros2 run depth_anything_v3_cpu depth_node_openvino
```
### 3. Live camera and depth viewer

```bash
source /opt/ros/jazzy/setup.bash
cd ~/depth-anything-v3-ros2
python3 pointcloud/live_viewer.py

```
### 4. Point cloud publisher

```bash
source /opt/ros/jazzy/setup.bash
cd ~/depth-anything-v3-ros2
python3 pointcloud/depth_to_cloud.py
```
## ROS 2 Topics

| Topic | Message Type | Description |
|---|---|---|
| `/camera/image_raw` | sensor_msgs/Image | Camera image |
| `/depth/image_openvino` | sensor_msgs/Image | Relative depth map |
| `/depth/points` | sensor_msgs/PointCloud2 | Colored 3D point cloud |

## Notes

- Depth values are relative, not metric distances.
- Inference runs on the CPU using OpenVINO.
- Performance depends on the CPU and input image size.

## Project Screenshots

### System Overview
![System Overview](screenshots/system_overview.png)

### Camera RGB Image
![Camera RGB](screenshots/camera_rgb.png)

### Grayscale Depth Map
![Depth Map](screenshots/depth_grayscale.png)

### 3D Point Cloud in RViz
![Point Cloud](screenshots/pointcloud_rviz.png)
