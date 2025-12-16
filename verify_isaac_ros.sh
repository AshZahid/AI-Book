#!/bin/bash

# Verify Isaac ROS packages installation
# This script checks if the required Isaac ROS packages are installed

echo "Verifying Isaac ROS packages installation..."

# Check if Isaac ROS common is available
if dpkg -l | grep -q "ros-humble-isaac-ros-common"; then
    echo "✓ ros-humble-isaac-ros-common is installed"
else
    echo "✗ ros-humble-isaac-ros-common is not installed"
    echo "To install: sudo apt install ros-humble-isaac-ros-common"
fi

# Check if Isaac ROS visual slam is available
if dpkg -l | grep -q "ros-humble-isaac-ros-visual-slam"; then
    echo "✓ ros-humble-isaac-ros-visual-slam is installed"
else
    echo "✗ ros-humble-isaac-ros-visual-slam is not installed"
    echo "To install: sudo apt install ros-humble-isaac-ros-visual-slam"
fi

# Check if Isaac ROS realsense is available
if dpkg -l | grep -q "ros-humble-isaac-ros-realsense"; then
    echo "✓ ros-humble-isaac-ros-realsense is installed"
else
    echo "✗ ros-humble-isaac-ros-realsense is not installed"
    echo "To install: sudo apt install ros-humble-isaac-ros-realsense"
fi

# Check if Isaac ROS gxf is available
if dpkg -l | grep -q "ros-humble-isaac-ros-gxf"; then
    echo "✓ ros-humble-isaac-ros-gxf is installed"
else
    echo "✗ ros-humble-isaac-ros-gxf is not installed"
    echo "To install: sudo apt install ros-humble-isaac-ros-gxf"
fi

# Check for Isaac ROS build interfaces
if dpkg -l | grep -q "ros-humble-isaac-ros-build-interfaces"; then
    echo "✓ ros-humble-isaac-ros-build-interfaces is installed"
else
    echo "✗ ros-humble-isaac-ros-build-interfaces is not installed"
    echo "To install: sudo apt install ros-humble-isaac-ros-build-interfaces"
fi

# Check for Isaac ROS test packages
if dpkg -l | grep -q "ros-humble-isaac-ros-test"; then
    echo "✓ ros-humble-isaac-ros-test is installed"
else
    echo "✗ ros-humble-isaac-ros-test is not installed"
    echo "To install: sudo apt install ros-humble-isaac-ros-test"
fi

echo ""
echo "Isaac ROS packages verification completed."
echo "Note: If packages are missing, they were likely installed during Phase 1 setup."