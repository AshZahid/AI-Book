# Quickstart Guide: Chapter 10: AI-Robot Brain Development

**Date**: 2025-12-08
**Feature**: 1-isaac-sim-vslam-agents
**Related Plan**: [specs/1-isaac-sim-vslam-agents/plan.md](specs/1-isaac-sim-vslam-agents/plan.md)

## Overview

This quickstart guide provides the essential steps to get started with Chapter 10: AI-Robot Brain Development, focusing on integrating NVIDIA Isaac Sim with Claude Code Agents for VSLAM and manipulation tasks.

## Prerequisites

Before beginning this chapter, ensure you have:

1. **System Requirements**:
   - Ubuntu 22.04 LTS
   - NVIDIA GPU with RTX capabilities (for Isaac Sim)
   - CUDA 11.8 or higher
   - At least 32GB RAM
   - 100GB+ free disk space

2. **Software Dependencies**:
   - ROS 2 Humble Hawksbill
   - NVIDIA Isaac Sim 2023.1.1
   - Python 3.10+
   - Docker and Docker Compose
   - Git

3. **Hardware (for real deployment)**:
   - NVIDIA Jetson Orin Nano
   - Intel RealSense D435i depth camera
   - Go2 or G1 robotic actuators

## Setup Instructions

### 1. Environment Setup (Module 1: ROS 2 Environment Setup and Integration)

1. Install ROS 2 Humble Hawksbill:
   ```bash
   sudo apt update
   sudo apt install software-properties-common
   sudo add-apt-repository universe
   sudo apt update
   sudo apt install ros-humble-desktop
   sudo apt install python3-rosdep python3-rosinstall python3-rosinstall-generator python3-wstool build-essential
   ```

2. Set up ROS 2 workspace:
   ```bash
   mkdir -p ~/isaac_ws/src
   cd ~/isaac_ws
   colcon build
   source install/setup.bash
   ```

3. Install Isaac ROS packages:
   ```bash
   cd ~/isaac_ws/src
   git clone https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_common.git
   git clone https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_visual_slam.git
   git clone https://github.com/NVIDIA-ISAAC-ROS/isaac_ros_realsense.git
   cd ~/isaac_ws
   rosdep install --from-paths src --ignore-src -r -y
   colcon build
   source install/setup.bash
   ```

### 2. Isaac Sim Installation (Module 2: NVIDIA Isaac Sim Environment Configuration)

1. Download and install NVIDIA Isaac Sim from the NVIDIA Developer website
2. Launch Isaac Sim and verify the installation:
   ```bash
   /path/to/isaac-sim/python.sh
   ```

3. Set up Isaac Sim environment variables:
   ```bash
   export ISAACSIM_PATH=/path/to/isaac-sim
   export PYTHONPATH=$ISAACSIM_PATH/python:$PYTHONPATH
   ```

### 3. RealSense D435i Integration (Module 3: RealSense D435i Sensor Integration and VSLAM)

1. Install RealSense SDK:
   ```bash
   sudo apt-key adv --keyserver keyserver.ubuntu.com --recv-key F6E65AC044F831AC80A06380C8B3A55A6F3EFCDE
   sudo add-apt-repository "deb https://librealsense.intel.com/Debian/apt-repo $(lsb_release -cs) main" -u
   sudo apt-get update
   sudo apt-get install librealsense2-dkms
   sudo apt-get install librealsense2-dev
   ```

2. Test RealSense camera:
   ```bash
   realsense-viewer
   ```

### 4. Claude Code Agent Framework (Module 4: Claude Code Agent Framework Development)

1. Clone the Claude Code Agent framework:
   ```bash
   git clone https://github.com/your-org/claude-code-agent-framework.git
   cd claude-code-agent-framework
   pip install -e .
   ```

2. Verify the installation:
   ```bash
   python -c "import claude_agent; print('Claude Agent Framework installed successfully')"
   ```

### 5. Agent Skill Development (Module 5: Agent Skill Creation for VSLAM and Manipulation)

1. Create a new VSLAM agent skill:
   ```bash
   mkdir -p ~/robot_skills/vslam_agent
   cd ~/robot_skills/vslam_agent
   ```

2. Create the skill configuration file (`vslam_agent.yaml`):
   ```yaml
   skill_id: "vslam-navigation-001"
   name: "VSLAM Navigation Skill"
   description: "Enables the robot to navigate using visual-inertial odometry"
   type: "vslam"
   version: "1.0.0"
   config:
     tracking_rate: 60
     mapping_rate: 30
     enable_imu_fusion: true
     use_gpu: true
   dependencies:
     - "sensor-interface"
     - "motion-control"
   ```

3. Create the Python implementation (`vslam_skill.py`):
   ```python
   from claude_agent import BaseSkill
   import numpy as np

   class VSLAMNavigationSkill(BaseSkill):
       def __init__(self, config):
           super().__init__(config)
           self.tracking_rate = config.get("tracking_rate", 60)
           self.mapping_rate = config.get("mapping_rate", 30)
           self.enable_imu_fusion = config.get("enable_imu_fusion", True)
           self.use_gpu = config.get("use_gpu", True)

       def execute(self, sensor_data):
           # Process VSLAM data and return navigation commands
           pose_estimate = self.process_vslam_data(sensor_data)
           navigation_commands = self.generate_navigation_commands(pose_estimate)
           return navigation_commands

       def process_vslam_data(self, sensor_data):
           # Implementation for processing VSLAM data
           pass

       def generate_navigation_commands(self, pose_estimate):
           # Implementation for generating navigation commands
           pass
   ```

### 6. Edge Deployment (Module 6: Edge Deployment Stack and Integration)

1. Prepare the Jetson Orin Nano deployment:
   ```bash
   # Install Jetson Inference on Jetson Orin Nano
   git clone https://github.com/dusty-nv/jetson-inference.git
   cd jetson-inference
   docker/build.sh
   docker/run.sh
   ```

2. Deploy agent skills to Jetson:
   ```bash
   # Copy agent skills to Jetson
   scp -r ~/robot_skills jetson@jetson-ip:/home/jetson/

   # Run the agent on Jetson
   ssh jetson@jetson-ip
   cd /home/jetson/robot_skills
   python -m vslam_agent.vslam_skill
   ```

## Running the Simulation

1. Launch Isaac Sim with the robot environment:
   ```bash
   cd $ISAACSIM_PATH
   ./isaac-sim --exec "from omni.isaac.kit import SimulationApp; app = SimulationApp(); import omni.isaac.core.utils.carb as carb_utils; carb_utils.set_carb_setting(app._settings, '/app/player/playSimOnStartup', True); app.run()"
   ```

2. Start the ROS 2 bridge:
   ```bash
   source ~/isaac_ws/install/setup.bash
   ros2 launch isaac_ros_visual_slam visual_slam.launch.py
   ```

3. Run the Claude Code Agent:
   ```bash
   python -m claude_agent.agent_runner --skill vslam_agent.yaml
   ```

## Testing and Validation

1. Verify VSLAM performance:
   - Check that pose estimation latency is below 50ms
   - Validate that the agent correctly processes sensor data streams
   - Confirm that navigation commands are generated appropriately

2. Test manipulation tasks:
   - Deploy the manipulation agent skill
   - Verify 95% success rate for grasping tasks
   - Validate object manipulation and placement accuracy

## Next Steps

After completing this quickstart:

1. Proceed to Module 1 (Chapter 10.1) for detailed ROS 2 integration
2. Move to Module 2 (Chapter 10.2) for Isaac Sim configuration
3. Continue through Modules 3-6 to complete the full AI-Robot Brain Development curriculum
4. Implement the frontend/auth section for personalization features
5. Integrate the RAG system for contextual content retrieval
6. Ensure Urdu translation readiness for all technical terms

## Troubleshooting

- **Isaac Sim won't launch**: Verify NVIDIA GPU drivers and CUDA installation
- **RealSense camera not detected**: Check USB permissions and SDK installation
- **High VSLAM latency**: Ensure GPU acceleration is enabled and sufficient
- **Agent skill fails to load**: Verify YAML configuration syntax and dependencies