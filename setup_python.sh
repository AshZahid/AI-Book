#!/bin/bash

# Python 3.10 Environment Setup Script for Isaac Sim VSLAM Agents
# This script configures Python 3.10 with necessary libraries for VSLAM and robotics development
# Target Platform: Ubuntu 22.04 LTS

set -e  # Exit immediately if a command exits with a non-zero status

echo "Starting Python 3.10 environment setup with necessary libraries..."

# Verify Python 3.10 is installed
if ! command -v python3.10 &> /dev/null; then
    echo "Python 3.10 not found. Installing..."
    sudo apt update
    sudo apt install -y python3.10 python3.10-dev python3.10-venv python3-pip
else
    echo "Python 3.10 found:"
    python3.10 --version
fi

# Upgrade pip
python3.10 -m pip install --upgrade pip

# Create a virtual environment (optional but recommended)
if [ ! -d "$HOME/isaac_env" ]; then
    echo "Creating Python virtual environment for Isaac Sim project..."
    python3.10 -m venv $HOME/isaac_env
    echo "Virtual environment created at ~/isaac_env"
    echo "To activate: source ~/isaac_env/bin/activate"
fi

# Activate virtual environment if it exists (we'll install globally for system access)
# source $HOME/isaac_env/bin/activate

# Install core scientific computing libraries
echo "Installing core libraries (NumPy, SciPy, Matplotlib)..."
pip3 install numpy==1.22.2 scipy matplotlib

# Install PyTorch with CUDA support (for GPU acceleration)
echo "Installing PyTorch with CUDA support..."
pip3 install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Install OpenCV for computer vision tasks
echo "Installing OpenCV..."
pip3 install opencv-python opencv-contrib-python

# Install robotics-specific libraries
echo "Installing robotics libraries..."
pip3 install transforms3d pyquaternion
pip3 install sensor_msgs geometry_msgs nav_msgs
pip3 install tf2_ros tf2_geometry_msgs

# Install RealSense support
echo "Installing RealSense support..."
pip3 install pyrealsense2

# Install additional useful libraries for VSLAM
echo "Installing VSLAM libraries..."
pip3 install open3d
pip3 install trimesh
pip3 install plyfile
pip3 install imageio

# Install data processing libraries
echo "Installing data processing libraries..."
pip3 install pandas scikit-learn scikit-image
pip3 install pillow

# Install networking and communication libraries
echo "Installing communication libraries..."
pip3 install websockets
pip3 install paho-mqtt
pip3 install requests

# Install visualization libraries
echo "Installing visualization libraries..."
pip3 install plotly
pip3 install seaborn
pip3 install pygame

# Install Isaac Sim specific Python dependencies
echo "Installing Isaac Sim Python dependencies..."
pip3 install omni-isaac-gym-envs
pip3 install omni-isaac-orbit

# Install development tools
echo "Installing development tools..."
pip3 install jupyter notebook
pip3 install black flake8 mypy
pip3 install pytest pytest-cov

# Install YAML processing (for configuration files)
pip3 install pyyaml

# Verify installations
echo "Verifying key Python packages..."
python3.10 -c "import numpy; print(f'NumPy version: {numpy.__version__}')"
python3.10 -c "import torch; print(f'PyTorch version: {torch.__version__}'); print(f'CUDA available: {torch.cuda.is_available()}')"
python3.10 -c "import cv2; print(f'OpenCV version: {cv2.__version__}')"
python3.10 -c "import transforms3d; print('Transforms3d available')"
python3.10 -c "import pyrealsense2; print('Pyrealsense2 available')"

# Create a requirements file for the project
echo "Creating requirements.txt file..."
cat > requirements.txt << EOF
numpy==1.22.2
scipy
matplotlib
torch==2.0.0
torchvision==0.15.0
torchaudio==2.0.0
opencv-python==4.8.0.74
opencv-contrib-python==4.8.0.74
transforms3d
pyquaternion
pyrealsense2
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
jupyter
black
flake8
mypy
pytest
pytest-cov
pyyaml
sensor_msgs
geometry_msgs
nav_msgs
tf2_ros
tf2_geometry_msgs
EOF

echo "Python 3.10 environment setup completed successfully!"
echo "Key packages installed:"
echo "- NumPy, SciPy, Matplotlib for scientific computing"
echo "- PyTorch with CUDA support for deep learning"
echo "- OpenCV for computer vision"
echo "- RealSense support for sensor integration"
echo "- Robotics-specific libraries (transforms3d, pyquaternion)"
echo "- Isaac Sim dependencies"
echo ""
echo "To activate the virtual environment: source ~/isaac_env/bin/activate"