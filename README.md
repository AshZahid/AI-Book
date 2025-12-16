# Chapter 10: AI-Robot Brain Development

This project implements **Chapter 10: AI-Robot Brain Development**, focusing on integrating **NVIDIA Isaac Sim** with **Claude Code Agents** for **VSLAM** (Visual Simultaneous Localization and Mapping) and manipulation tasks. The implementation is structured as 6 distinct modules (10.1-10.6) that serve as standalone mini-chapters, each covering specific aspects of AI-robot brain development.

## Project Structure

```
src/
├── isaac_sim/           # Isaac Sim integration and agents
│   ├── vslam_agent/     # VSLAM agent implementation
│   ├── manipulation_agent/ # Manipulation agent implementation
│   └── sensors/         # Sensor interfaces and simulation
├── ros2/                # ROS 2 interfaces and bridge
├── jetson/              # Jetson deployment components
└── common/              # Shared utilities and frameworks
```

## Setup Requirements

- **Ubuntu 22.04 LTS**
- **NVIDIA GPU** with CUDA support (RTX series recommended)
- **Python 3.10**
- **ROS 2 Humble Hawksbill**
- **NVIDIA Isaac Sim 2023.1.1**

## Quick Setup

1. Clone the repository
2. Run the setup scripts in order:
   ```bash
   chmod +x setup_dependencies.sh setup_ros.sh setup_python.sh setup_isaac_sim.sh setup_realsense.sh setup_docker.sh
   ./setup_dependencies.sh
   ./setup_ros.sh
   ./setup_python.sh
   ./setup_isaac_sim.sh  # Follow instructions for Isaac Sim download
   ./setup_realsense.sh
   ./setup_docker.sh
   ```

## Modules Overview

1. **Module 10.1**: ROS 2 Environment Setup and Integration
2. **Module 10.2**: NVIDIA Isaac Sim Environment Configuration
3. **Module 10.3**: RealSense D435i Sensor Integration and VSLAM
4. **Module 10.4**: Claude Code Agent Framework Development
5. **Module 10.5**: Agent Skill Creation for VSLAM and Manipulation
6. **Module 10.6**: Edge Deployment Stack and Integration

## Academic Focus

This implementation maintains an academic, highly technical tone with bolded technical terms as required for Q-Level quality. All technical definitions and hardware names are prepared for Urdu translation.

## Performance Goals

- **VSLAM** data processing with less than 50ms latency
- **95%** success rate for manipulation tasks
- Real-time processing capabilities for deployment on NVIDIA Jetson platforms

For detailed setup instructions, see [setup.md](setup.md).