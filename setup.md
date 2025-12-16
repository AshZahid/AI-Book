# Setup Guide: Chapter 10: AI-Robot Brain Development

**Date**: 2025-12-10
**Feature**: 1-isaac-sim-vslam-agents
**Related Plan**: [specs/1-isaac-sim-vslam-agents/plan.md](specs/1-isaac-sim-vslam-agents/plan.md)

## Overview

This document provides a comprehensive setup guide for **Chapter 10: AI-Robot Brain Development**, focusing on the integration of **NVIDIA Isaac Sim** with **Claude Code Agents** for **VSLAM** (Visual Simultaneous Localization and Mapping) and manipulation tasks. The setup encompasses multiple technology stacks including **ROS 2 Humble**, **Isaac Sim 2023.1.1**, **Intel RealSense D435i** simulation, and **NVIDIA Jetson** deployment scenarios.

## Setup Components

### 1. **ROS 2 Humble Hawksbill** Environment

The **ROS 2 Humble Hawksbill** environment serves as the foundational middleware for robotics applications. This **LTS (Long Term Support)** distribution provides stability and extensive community support for robotics development. The installation includes:

- Core **ROS 2** packages and development tools
- **Isaac ROS** integration packages for perception and navigation
- **ROS Bridge** for communication with **Isaac Sim**
- Custom message and service definitions for **VSLAM** and manipulation tasks

### 2. **NVIDIA Isaac Sim** 2023.1.1 Installation

**Isaac Sim** provides high-fidelity simulation capabilities for robotics development. The 2023.1.1 version includes:

- Advanced physics engine for realistic simulation
- **RealSense D435i** sensor simulation with depth, RGB, and IMU data
- Omniverse integration for collaborative simulation environments
- Pre-built robot models and environments suitable for **VSLAM** testing

### 3. **Python 3.10** Environment Configuration

The **Python 3.10** environment is configured with essential libraries for **VSLAM** and robotics development:

- **PyTorch** for deep learning and neural network processing
- **OpenCV** for computer vision and image processing
- **NumPy** for numerical computing and array operations
- **RealSense** Python bindings for sensor data processing
- Robotics-specific libraries including **transforms3d** and **pyquaternion**

### 4. **Intel RealSense D435i** Integration

The **Intel RealSense D435i** sensor simulation provides realistic depth, RGB, and IMU data streams for **VSLAM** algorithms. The integration includes:

- **RealSense SDK** for sensor data processing
- **ROS 2** RealSense packages for seamless integration
- Python bindings for direct sensor access
- Udev rules for proper device access permissions

### 5. **Docker** and Containerization

Containerization using **Docker** enables consistent deployment across different environments:

- **Docker** Engine with NVIDIA Container Toolkit for GPU acceleration
- **Docker Compose** for multi-container orchestration
- Sample container configurations for **Isaac Sim** deployment
- **NVIDIA** runtime configuration for GPU-accelerated containers

## Directory Structure

The project follows the architecture specified in the implementation plan:

```
src/
├── isaac_sim/
│   ├── vslam_agent/
│   │   ├── __init__.py
│   │   ├── vslam_skill.py
│   │   └── config/
│   │       └── vslam_agent.yaml
│   ├── manipulation_agent/
│   │   ├── __init__.py
│   │   ├── manipulation_skill.py
│   │   └── config/
│   │       └── manipulation_agent.yaml
│   └── sensors/
│       ├── __init__.py
│       ├── realsense_sim.py
│       └── sensor_interfaces.py
├── ros2/
│   ├── interfaces/
│   │   ├── __init__.py
│   │   └── msg_srv_definitions.py
│   └── bridge/
│       ├── __init__.py
│       └── ros2_isaac_bridge.py
├── jetson/
│   ├── deployment/
│   │   ├── __init__.py
│   │   ├── deploy_agent.py
│   │   └── config/
│   │       └── jetson_config.yaml
│   └── edge_stack/
│       ├── __init__.py
│       ├── orin_nano_interface.py
│       └── actuator_control.py
└── common/
    ├── agent_framework/
    │   ├── __init__.py
    │   ├── base_agent.py
    │   └── skill_registry.py
    └── utils/
        ├── __init__.py
        ├── logger.py
        └── translator_helper.py
```

## Setup Scripts

### 1. ROS 2 Setup
Execute `setup_ros.sh` to install **ROS 2 Humble** with **Isaac ROS** packages:
```bash
chmod +x setup_ros.sh
./setup_ros.sh
```

### 2. System Dependencies
Execute `setup_dependencies.sh` to install system-level dependencies:
```bash
chmod +x setup_dependencies.sh
./setup_dependencies.sh
```

### 3. Python Environment
Execute `setup_python.sh` to configure the **Python 3.10** environment:
```bash
chmod +x setup_python.sh
./setup_python.sh
```

### 4. Isaac Sim Setup
Execute `setup_isaac_sim.sh` for **Isaac Sim** installation instructions:
```bash
chmod +x setup_isaac_sim.sh
./setup_isaac_sim.sh
```

### 5. RealSense Integration
Execute `setup_realsense.sh` to install **RealSense D435i** drivers and SDK:
```bash
chmod +x setup_realsense.sh
./setup_realsense.sh
```

### 6. Docker Configuration
Execute `setup_docker.sh` to set up containerization:
```bash
chmod +x setup_docker.sh
./setup_docker.sh
```

## Urdu Translation Readiness

All technical terms and hardware names have been prepared for **Urdu** translation:

- **ROS 2 Humble Hawksbill** → ROS 2 ہمبل ہاکسبل
- **NVIDIA Isaac Sim** → NVIDIA اسیک سیم
- **Intel RealSense D435i** → انٹیل ریل سینس D435i
- **VSLAM** → وی ایس ایل اے ایم (Visual Simultaneous Localization and Mapping)
- **Python 3.10** → پائی تھون 3.10
- **Docker** → ڈوکر

A comprehensive glossary of technical terms with **Urdu** equivalents will be maintained in the `translator_helper.py` module.

## Performance Requirements

The setup ensures the following performance requirements:

- **VSLAM** data processing with less than 50ms latency
- **95%** success rate for manipulation tasks
- Real-time communication between **Isaac Sim** and **ROS 2** nodes
- GPU-accelerated processing for deep learning algorithms

## Validation

After completing the setup, verify the installation by:

1. Confirming **ROS 2 Humble** is properly sourced in your environment
2. Verifying **Isaac Sim** can be launched (after downloading from NVIDIA)
3. Testing **RealSense** Python bindings with the provided test script
4. Ensuring **Docker** can run GPU-accelerated containers
5. Validating the project directory structure matches the specification

## Conclusion

This comprehensive setup provides the foundation for **Chapter 10: AI-Robot Brain Development**, enabling the integration of **NVIDIA Isaac Sim** with **Claude Code Agents** for advanced **VSLAM** and manipulation tasks. The multi-component architecture supports both simulation and real-world deployment scenarios with the **NVIDIA Jetson** platform.