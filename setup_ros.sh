#!/bin/bash

# ROS 2 Humble Hawksbill Setup Script for Isaac Sim Integration
# This script installs ROS 2 Humble Hawksbill with required packages for Isaac Sim integration
# Target Platform: Ubuntu 22.04 LTS

set -e  # Exit immediately if a command exits with a non-zero status

echo "Starting ROS 2 Humble Hawksbill installation for Isaac Sim integration..."

# Update system packages
sudo apt update && sudo apt upgrade -y

# Set locale to avoid issues with ROS 2
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8

# Add ROS 2 repository
if [ ! -f /etc/apt/sources.list.d/ros2.list ]; then
    sudo apt install -y software-properties-common
    sudo add-apt-repository universe
    sudo apt update
    sudo apt install -y curl gnupg lsb-release
    sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
fi

# Install ROS 2 Humble packages
sudo apt update
sudo apt install -y ros-humble-desktop ros-humble-ros-base

# Install ROS 2 development tools
sudo apt install -y python3-colcon-common-extensions python3-rosdep python3-vcstool

# Install additional packages required for Isaac Sim integration
sudo apt install -y ros-humble-rosbridge-suite ros-humble-rosbridge-server ros-humble-rosbridge-library
sudo apt install -y ros-humble-navigation2 ros-humble-nav2-bringup
sudo apt install -y ros-humble-teleop-tools ros-humble-joy

# Install Python dependencies
sudo apt install -y python3-pip python3-rosinstall python3-rosinstall-generator python3-wstool build-essential

# Initialize rosdep
if [ ! -f /etc/ros/rosdep/sources.list.d/20-default.list ]; then
    sudo rosdep init
fi
rosdep update

# Install Isaac ROS dependencies
sudo apt install -y ros-humble-isaac-ros-common ros-humble-isaac-ros-visual-slam
sudo apt install -y ros-humble-isaac-ros-realsense ros-humble-isaac-ros-gxf
sudo apt install -y ros-humble-isaac-ros-build-interfaces ros-humble-isaac-ros-test

# Install additional required packages
sudo apt install -y python3-opencv python3-pygame python3-rosdep
sudo apt install -y libgstreamer-plugins-base1.0-dev libgstrtspserver-1.0-dev libopencv-dev

# Create ROS 2 workspace for Isaac Sim integration
if [ ! -d "$HOME/isaac_ws/src" ]; then
    echo "Creating ROS 2 workspace at ~/isaac_ws/src"
    mkdir -p $HOME/isaac_ws/src
    cd $HOME/isaac_ws
    colcon build --symlink-install
fi

# Setup ROS 2 environment
echo "Setting up ROS 2 environment..."

# Add sourcing to bashrc if not already present
if ! grep -q "source /opt/ros/humble/setup.bash" ~/.bashrc; then
    echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
fi

if ! grep -q "source \$HOME/isaac_ws/install/setup.bash" ~/.bashrc; then
    echo "source \$HOME/isaac_ws/install/setup.bash" >> ~/.bashrc
fi

# Source the environment in current session
source /opt/ros/humble/setup.bash
source $HOME/isaac_ws/install/setup.bash

# Install Python packages required for Isaac Sim integration
pip3 install --user torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip3 install --user opencv-python numpy scipy matplotlib

# Verify installation
echo "Verifying ROS 2 Humble installation..."
ros2 --version
echo "ROS 2 Humble installation completed successfully!"
echo "Isaac Sim integration packages installed:"
echo "- isaac-ros-common"
echo "- isaac-ros-visual-slam"
echo "- isaac-ros-realsense"
echo "- rosbridge-suite"
echo ""
echo "To use ROS 2, either restart your terminal or run: source ~/.bashrc"