#!/bin/bash

# Verify ROS 2 Humble Hawksbill Installation
# This script verifies that ROS 2 Humble is properly installed with required packages

echo "Verifying ROS 2 Humble Hawksbill installation..."

# Check if ROS 2 Humble is installed
if command -v ros2 &> /dev/null; then
    echo "✓ ROS 2 command line tool is available"
    echo "  ROS 2 version: $(ros2 --version)"
else
    echo "✗ ROS 2 command line tool is not available"
    echo "  Please install ROS 2 Humble first using setup_ros.sh"
    exit 1
fi

# Check if ROS 2 environment is sourced
if [ -z "$ROS_DISTRO" ] || [ "$ROS_DISTRO" != "humble" ]; then
    echo "⚠ ROS 2 environment may not be sourced"
    echo "  Please source ROS 2 environment: source /opt/ros/humble/setup.bash"
else
    echo "✓ ROS 2 Humble environment is properly sourced"
    echo "  ROS Distribution: $ROS_DISTRO"
fi

# Check for required ROS 2 packages
echo ""
echo "Checking for required ROS 2 packages..."

REQUIRED_PACKAGES=(
    "ros-humble-ros-base"
    "ros-humble-desktop"
    "ros-humble-rosbridge-suite"
    "ros-humble-navigation2"
    "ros-humble-nav2-bringup"
    "ros-humble-teleop-tools"
    "ros-humble-isaac-ros-common"
    "ros-humble-isaac-ros-visual-slam"
    "ros-humble-isaac-ros-realsense"
    "ros-humble-isaac-ros-gxf"
    "ros-humble-realsense2-camera"
    "ros-humble-realsense2-description"
    "python3-colcon-common-extensions"
    "python3-rosdep"
    "python3-vcstool"
)

INSTALLED_COUNT=0
TOTAL_COUNT=${#REQUIRED_PACKAGES[@]}

for package in "${REQUIRED_PACKAGES[@]}"; do
    if dpkg -l | grep -q "$package"; then
        echo "✓ $package is installed"
        ((INSTALLED_COUNT++))
    else
        echo "✗ $package is not installed"
    fi
done

echo ""
echo "Installation summary: $INSTALLED_COUNT/$TOTAL_COUNT packages installed"

# Check for ROS 2 workspace
if [ -d "$HOME/isaac_ws" ]; then
    echo "✓ ROS 2 workspace found at $HOME/isaac_ws"
else
    echo "✗ ROS 2 workspace not found at $HOME/isaac_ws"
fi

# Test basic ROS 2 functionality
echo ""
echo "Testing basic ROS 2 functionality..."

# Try to run a simple ROS 2 command
if ros2 pkg list > /dev/null 2>&1; then
    echo "✓ Basic ROS 2 functionality test passed"
else
    echo "✗ Basic ROS 2 functionality test failed"
fi

echo ""
echo "ROS 2 Humble verification completed."
echo "Note: If packages are missing, they were likely installed during Phase 1 setup."