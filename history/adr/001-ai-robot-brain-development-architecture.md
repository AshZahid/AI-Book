# ADR-1: AI-Robot Brain Development Architecture

## Status
Proposed

## Context
For Chapter 10: AI-Robot Brain Development in the "Physical AI & Humanoid Robotics" textbook, we need to establish an architecture that integrates multiple complex technologies: ROS 2, NVIDIA Isaac Sim, Intel RealSense D435i, and Claude Code Agent Skills. The architecture must support both simulation and real-world deployment while maintaining educational value for students.

## Decision
We will implement a modular architecture with six distinct modules that serve as standalone mini-chapters:

1. **ROS 2 Environment Setup and Integration** - Establish ROS 2 Humble as the middleware
2. **NVIDIA Isaac Sim Environment Configuration** - Use Isaac Sim 2023.1.1 for high-fidelity simulation
3. **RealSense D435i Sensor Integration and VSLAM** - Implement VSLAM using Isaac ROS packages
4. **Claude Code Agent Framework Development** - Create a skill-based agent framework
5. **Agent Skill Creation for VSLAM and Manipulation** - Develop specific skills using Python/YAML
6. **Edge Deployment Stack and Integration** - Deploy on NVIDIA Jetson Orin Nano with Go2/G1 actuators

## Alternatives Considered
- **Monolithic architecture**: Rejected due to complexity and reduced educational value
- **Different simulation platforms**: Gazebo was considered but Isaac Sim chosen for better NVIDIA hardware integration
- **Different agent frameworks**: Third-party frameworks rejected to maintain consistency with Claude Code ecosystem
- **Cloud-based processing**: Rejected due to latency requirements for real-time robotics

## Consequences
### Positive
- Clear separation of concerns improves maintainability and educational value
- Modular approach allows for independent development and testing
- Architecture mirrors real-world robotics deployments
- Supports both simulation and real-world deployment scenarios

### Negative
- Increased initial complexity due to multiple technology integrations
- Requires significant hardware resources for full implementation
- Learning curve for students to understand all components

## Technical Details
- **Language/Version**: Python 3.10, YAML for configuration
- **Primary Dependencies**: ROS 2 Humble, NVIDIA Isaac Sim, Isaac ROS packages
- **Target Platform**: Ubuntu 22.04, NVIDIA GPU with CUDA 11.8+
- **Performance Goals**: <50ms VSLAM latency, 95% manipulation success rate