#!/bin/bash

# Docker and Docker Compose Setup Script for Isaac Sim VSLAM Agents
# This script installs Docker and Docker Compose for containerized deployment scenarios
# Target Platform: Ubuntu 22.04 LTS

set -e  # Exit immediately if a command exits with a non-zero status

echo "Starting Docker and Docker Compose installation for Isaac Sim VSLAM Agents..."

# Remove old versions if present
sudo apt remove -y docker docker-engine docker.io containerd runc 2>/dev/null || true

# Update system packages
sudo apt update

# Install prerequisites
sudo apt install -y apt-transport-https ca-certificates curl gnupg lsb-release

# Add Docker's official GPG key
if [ ! -f /etc/apt/keyrings/docker.gpg ]; then
    sudo mkdir -p /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
fi

# Set up the Docker repository
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Update package index again
sudo apt update

# Install Docker Engine
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Alternative installation of Docker Compose if the plugin isn't available
if ! command -v docker-compose &> /dev/null; then
    # Install Docker Compose V2 as standalone if needed
    DOCKER_CONFIG=${DOCKER_CONFIG:-$HOME/.docker}
    mkdir -p $DOCKER_CONFIG/cli-plugins
    curl -SL https://github.com/docker/compose/releases/latest/download/docker-compose-linux-x86_64 -o $DOCKER_CONFIG/cli-plugins/docker-compose
    chmod +x $DOCKER_CONFIG/cli-plugins/docker-compose
fi

# Add current user to docker group
sudo groupadd docker 2>/dev/null || true  # Create group if it doesn't exist
sudo usermod -aG docker $USER

# Enable and start Docker service
sudo systemctl enable docker
sudo systemctl start docker

# Install NVIDIA Container Toolkit for GPU support in containers
if command -v nvidia-smi &> /dev/null; then
    echo "NVIDIA GPU detected, installing NVIDIA Container Toolkit..."

    # Add NVIDIA package repositories
    curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg

    curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

    # Update package list
    sudo apt update

    # Install NVIDIA Container Toolkit
    sudo apt install -y nvidia-container-toolkit

    # Configure Docker to use NVIDIA runtime
    sudo nvidia-ctk runtime configure --runtime=docker
    sudo systemctl restart docker
fi

# Create a sample Docker Compose file for Isaac Sim
cat > docker-compose.yml << 'EOF'
version: '3.8'

services:
  isaac-sim:
    image: nvcr.io/nvidia/isaac-sim:2023.1.1
    environment:
      - "NVIDIA_VISIBLE_DEVICES=all"
      - "NVIDIA_DRIVER_CAPABILITIES=all"
    volumes:
      - ${HOME}/.nvidia-omniverse/isaac-sim/cache/kit:/isaac-sim/cache/kit:rw
      - ${HOME}/.nvidia-omniverse/isaac-sim/cache/ov:/isaac-sim/cache/ov:rw
      - ${HOME}/.nvidia-omniverse/isaac-sim/cache/pip:/isaac-sim/cache/pip:rw
      - ${HOME}/.nvidia-omniverse/isaac-sim/cache/glcache:/isaac-sim/cache/glcache:rw
      - ${HOME}/.nvidia-omniverse/isaac-sim/cache/computecache:/isaac-sim/cache/computecache:rw
      - ${HOME}/.nvidia-omniverse/isaac-sim/logs:/isaac-sim/logs:rw
      - ${HOME}/.nvidia-omniverse/isaac-sim/data:/isaac-sim/data:rw
      - ${HOME}/.nvidia-omniverse/isaac-sim/exts:/isaac-sim/exts:rw
    devices:
      - /dev/dri:/dev/dri
    ports:
      - "8211:8211"
      - "8111:8111"
    runtime: nvidia
    stdin_open: true
    tty: true
    entrypoint: ["bash", "-c", "source /opt/ros/humble/setup.bash && /isaac-sim/kit/isaac-sim.server.linux-x86_64 --/Isaac/Engine/UseHeadlessMode=True"]
EOF

# Create a sample Dockerfile for VSLAM agents
cat > Dockerfile << 'EOF'
# Use NVIDIA PyTorch container as base
FROM nvcr.io/nvidia/pytorch:23.01-py3

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV NVIDIA_VISIBLE_DEVICES=all
ENV NVIDIA_DRIVER_CAPABILITIES=all

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3-dev \
    python3-pip \
    build-essential \
    libssl-dev \
    libffi-dev \
    libxml2-dev \
    libxslt1-dev \
    libjpeg-dev \
    libpng-dev \
    libtiff5-dev \
    libopenjp2-7-dev \
    libavcodec-dev \
    libavformat-dev \
    libswscale-dev \
    libv4l-dev \
    libxvidcore-dev \
    libx264-dev \
    libgstreamer-plugins-base1.0-dev \
    libgstreamer1.0-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

# Set up ROS 2 environment
RUN apt-get update && apt-get install -y \
    ros-humble-desktop \
    python3-colcon-common-extensions \
    python3-rosdep \
    ros-humble-isaac-ros-common \
    ros-humble-isaac-ros-visual-slam \
    ros-humble-isaac-ros-realsense \
    && rm -rf /var/lib/apt/lists/*

# Source ROS 2 setup
RUN echo "source /opt/ros/humble/setup.bash" >> /etc/bash.bashrc

# Create workspace directory
WORKDIR /workspace

# Copy project files
COPY . .

# Set up entrypoint
CMD ["bash"]
EOF

# Create a sample requirements.txt file if it doesn't exist
if [ ! -f requirements.txt ]; then
    cat > requirements.txt << 'EOF'
numpy==1.22.2
scipy
matplotlib
torch==2.0.0
torchvision==0.15.0
torchaudio==2.0.0
opencv-python==4.8.0.74
pyrealsense2
transforms3d
pyquaternion
open3d
trimesh
plyfile
imageio
pandas
scikit-learn
scikit-image
pillow
websockets
paho-mqtt
requests
plotly
seaborn
pygame
omni-isaac-gym-envs
omni-isaac-orbit
pyyaml
sensor_msgs
geometry_msgs
nav_msgs
tf2_ros
tf2_geometry_msgs
EOF
fi

# Verify Docker installation
echo "Verifying Docker installation..."
docker --version
docker-compose --version

# Test Docker with a simple container
echo "Testing Docker functionality..."
if docker run --rm hello-world; then
    echo "Docker is working correctly!"
else
    echo "Docker test failed - this may be due to system configuration."
fi

# Test NVIDIA runtime if available
if command -v nvidia-smi &> /dev/null && [ -x /usr/bin/nvidia-ml-py ]; then
    echo "Testing NVIDIA Container Runtime..."
    if docker run --rm --gpus all nvidia/cuda:11.8-base-ubuntu20.04 nvidia-smi; then
        echo "NVIDIA Container Runtime is working correctly!"
    else
        echo "NVIDIA Container Runtime test failed - check NVIDIA drivers and container toolkit installation."
    fi
fi

echo "Docker and Docker Compose setup completed successfully!"
echo "Key components installed:"
echo "- Docker Engine with NVIDIA Container Toolkit (if NVIDIA GPU detected)"
echo "- Docker Compose V2"
echo "- Sample Dockerfile and docker-compose.yml for Isaac Sim"
echo ""
echo "To use Docker without sudo, log out and log back in, or run: newgrp docker"
echo "For Isaac Sim container deployment, use: docker-compose up -d"