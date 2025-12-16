#!/bin/bash

# Isaac Sim 2023.1.1 Setup Script
# This script outlines the steps to install NVIDIA Isaac Sim 2023.1.1 with Omniverse dependencies
# Target Platform: Ubuntu 22.04 LTS with NVIDIA GPU

set -e  # Exit immediately if a command exits with a non-zero status

echo "Starting Isaac Sim 2023.1.1 setup..."

# Check if running on Ubuntu 22.04
if ! lsb_release -r | grep -q "22.04"; then
    echo "Warning: This script is designed for Ubuntu 22.04 LTS"
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Check for NVIDIA GPU
if ! command -v nvidia-smi &> /dev/null; then
    echo "Error: NVIDIA GPU and drivers not detected. Please install NVIDIA drivers first."
    echo "Install with: sudo apt install nvidia-driver-535 nvidia-utils-535"
    exit 1
else
    echo "NVIDIA GPU detected:"
    nvidia-smi
fi

# Check CUDA version
if ! command -v nvcc &> /dev/null; then
    echo "CUDA not found, but NVIDIA drivers are installed."
else
    echo "CUDA version:"
    nvcc --version
fi

# Install Omniverse launcher prerequisites
echo "Installing Omniverse Launcher prerequisites..."

# Install required packages
sudo apt update
sudo apt install -y wget curl unzip python3 python3-pip

# Create Isaac Sim directory
ISAAC_SIM_DIR="$HOME/.nvidia-omniverse/isaac-sim"
mkdir -p $ISAAC_SIM_DIR

# Download Isaac Sim 2023.1.1 (Note: This requires NVIDIA Developer account)
echo "Isaac Sim 2023.1.1 installation requires:"
echo "1. NVIDIA Developer account (free registration at developer.nvidia.com)"
echo "2. Download Isaac Sim 2023.1.1 from https://developer.nvidia.com/isaac-sim"
echo "3. Place the downloaded file in your Downloads folder"

echo ""
echo "After downloading Isaac Sim 2023.1.1, please run the following commands manually:"
echo ""
echo "# Extract the downloaded file (replace filename with actual downloaded file)"
echo "# cd ~/Downloads"
echo "# tar -xzf isaac-sim-2023.1.1.tar.gz"
echo ""
echo "# Copy to Isaac Sim directory"
echo "# cp -r isaac-sim-2023.1.1 $ISAAC_SIM_DIR/"
echo ""
echo "# Set up Isaac Sim environment variables"
echo "export ISAACSIM_PATH=$ISAAC_SIM_DIR/isaac-sim-2023.1.1"
echo "export PYTHONPATH=\$ISAACSIM_PATH/python:\$PYTHONPATH"
echo "export PATH=\$ISAACSIM_PATH/python/bin:\$PATH"
echo ""
echo "# Add to bashrc for persistent environment variables"
echo 'echo "export ISAACSIM_PATH=$HOME/.nvidia-omniverse/isaac-sim/isaac-sim-2023.1.1" >> ~/.bashrc'
echo 'echo "export PYTHONPATH=\$ISAACSIM_PATH/python:\$PYTHONPATH" >> ~/.bashrc'
echo 'echo "export PATH=\$ISAACSIM_PATH/python/bin:\$PATH" >> ~/.bashrc'
echo 'source ~/.bashrc'

# Install Isaac Sim Python dependencies
echo "Installing Isaac Sim Python dependencies..."
pip3 install --user numpy==1.22.2 torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip3 install --user omni-isaac-gym-envs
pip3 install --user omni-isaac-orbit

# Install Isaac ROS bridge dependencies if ROS 2 is installed
if command -v ros2 &> /dev/null; then
    echo "ROS 2 detected, installing Isaac ROS bridge dependencies..."
    sudo apt install -y ros-humble-isaac-ros-common ros-humble-isaac-ros-visual-slam
    sudo apt install -y ros-humble-isaac-ros-realsense ros-humble-isaac-ros-gxf
else
    echo "ROS 2 not detected. Please run setup_ros.sh first."
fi

# Verify Isaac Sim dependencies
echo "Verifying Isaac Sim prerequisites..."
if python3 -c "import carb"; then
    echo "Isaac Sim Python modules available"
else
    echo "Isaac Sim Python modules not found - this is expected before installation"
fi

echo "Isaac Sim 2023.1.1 setup instructions completed!"
echo ""
echo "Next steps:"
echo "1. Download Isaac Sim 2023.1.1 from NVIDIA Developer website"
echo "2. Extract and install using the commands shown above"
echo "3. Verify installation by launching Isaac Sim"
echo ""
echo "For more information, visit: https://docs.omniverse.nvidia.com/isaacsim/latest/overview.html"