#!/bin/bash

# Setup Dependencies Script for Isaac Sim VSLAM Agents Project
# This script installs Ubuntu 22.04 dependencies, Isaac Sim prerequisites, and Python 3.10 environment
# Target Platform: Ubuntu 22.04 LTS with NVIDIA GPU

set -e  # Exit immediately if a command exits with a non-zero status

echo "Starting dependency setup for Isaac Sim VSLAM Agents project..."

# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python 3.10 and related packages
sudo apt install -y python3.10 python3.10-dev python3.10-venv python3-pip python3-dev python3-setuptools

# Verify Python 3.10 installation
echo "Python version:"
python3.10 --version

# Install essential build tools and libraries
sudo apt install -y build-essential cmake git pkg-config
sudo apt install -y libhdf5-serial-dev libhdf5-dev
sudo apt install -y libcanberra-gtk-module libcanberra-gtk3-module
sudo apt install -y libgomp1 libgl1-mesa-glx libglib2.0-0

# Install graphics and display libraries
sudo apt install -y mesa-utils libgl1-mesa-glx libgl1-mesa-dri
sudo apt install -y libgstreamer-plugins-base1.0-dev libgstrtspserver-1.0-dev libglib2.0-dev

# Install NVIDIA-specific dependencies (for Isaac Sim)
sudo apt install -y nvidia-driver-535 nvidia-utils-535 nvidia-cuda-toolkit
sudo apt install -y libnvinfer8 libnvinfer-dev libnvinfer-plugin8 libnvinfer-plugin-dev

# Install additional Python dependencies
sudo apt install -y python3-opencv python3-sklearn python3-skimage
sudo apt install -y python3-matplotlib python3-scipy python3-pandas

# Install Isaac Sim prerequisites
sudo apt install -y libssl-dev libffi-dev libxml2 libxslt1.1 libyaml-dev
sudo apt install -y libavcodec-dev libavformat-dev libswscale-dev
sudo apt install -y libgstreamer-plugins-base1.0-dev libgstreamer1.0-dev

# Install networking and communication libraries
sudo apt install -y libzmq3-dev libcurl4-openssl-dev libossp-uuid-dev
sudo apt install -y libusb-1.0-0-dev libopenni2-dev

# Install compression and format libraries
sudo apt install -y libjpeg-dev libpng-dev libtiff5-dev libopenjp2-7-dev
sudo apt install -y libavcodec-dev libavformat-dev libswscale-dev libv4l-dev
sudo apt install -y libxvidcore-dev libx264-dev

# Install Python packages for VSLAM and robotics
pip3 install --user numpy==1.22.2 scipy matplotlib
pip3 install --user opencv-python opencv-contrib-python
pip3 install --user torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip3 install --user pyrealsense2 transforms3d

# Install additional Python packages for robotics development
pip3 install --user transforms3d pyquaternion
pip3 install --user sensor_msgs geometry_msgs nav_msgs
pip3 install --user tf2_ros tf2_geometry_msgs

# Install Isaac Sim specific Python dependencies
pip3 install --user omni-isaac-gym-envs
pip3 install --user omni-isaac-orbit

# Setup Python virtual environment (optional but recommended)
if [ ! -d "$HOME/isaac_env" ]; then
    echo "Creating Python virtual environment for Isaac Sim project..."
    python3.10 -m venv $HOME/isaac_env
    echo "Virtual environment created at ~/isaac_env"
    echo "To activate: source ~/isaac_env/bin/activate"
fi

# Install additional system utilities
sudo apt install -y curl wget unzip htop iotop
sudo apt install -y docker.io docker-compose-v2

# Configure Docker for current user (optional)
if command -v docker &> /dev/null; then
    sudo usermod -aG docker $USER
    echo "Added $USER to docker group. You may need to log out and back in for changes to take effect."
fi

# Verify installations
echo "Verifying key installations..."
python3.10 --version
pip3 --version
nvcc --version 2>/dev/null || echo "CUDA not found (this is expected if running on non-NVIDIA system)"

echo "Dependency setup completed successfully!"
echo "Key components installed:"
echo "- Python 3.10 with essential packages (numpy, opencv, torch)"
echo "- NVIDIA drivers and CUDA toolkit (if NVIDIA GPU detected)"
echo "- Graphics and display libraries for Isaac Sim"
echo "- Robotics and VSLAM development packages"