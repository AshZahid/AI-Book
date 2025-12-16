#!/bin/bash

# Intel RealSense D435i Setup Script for Isaac Sim Integration
# This script installs Intel RealSense D435i drivers and SDK for sensor simulation
# Target Platform: Ubuntu 22.04 LTS

set -e  # Exit immediately if a command exits with a non-zero status

echo "Starting Intel RealSense D435i driver and SDK installation..."

# Add Intel RealSense repository
if [ ! -f /etc/apt/sources.list.d/realsense.list ]; then
    sudo apt-key adv --keyserver keyserver.ubuntu.com --recv-key F6E65AC044F831AC80A06380C8B3A55A6F3EFCDE || sudo apt-key adv --keyserver hkp://keyserver.ubuntu.com:80 --recv-key F6E65AC044F831AC80A06380C8B3A55A6F3EFCDE
    sudo add-apt-repository "deb https://librealsense.intel.com/Debian/apt-repo $(lsb_release -cs) main" -y
fi

# Update package list
sudo apt update

# Install RealSense SDK
sudo apt install -y librealsense2-dkms
sudo apt install -y librealsense2-dev librealsense2-utils
sudo apt install -y librealsense2-tools librealsense2-gl

# Install ROS 2 RealSense packages if ROS 2 is available
if command -v ros2 &> /dev/null; then
    echo "ROS 2 detected, installing RealSense ROS 2 packages..."
    sudo apt install -y ros-humble-realsense2-camera ros-humble-realsense2-description
else
    echo "ROS 2 not detected. Install ROS 2 first using setup_ros.sh."
fi

# Install Python bindings
pip3 install pyrealsense2

# Install additional dependencies for Isaac Sim integration
sudo apt install -y libusb-1.0-0-dev libssl-dev libudev-dev
sudo apt install -y libglfw3-dev libgl1-mesa-dev libglx-mesa-dev

# Create udev rules for RealSense devices (if not already created by DKMS)
if [ ! -f /etc/udev/rules.d/99-realsense-libusb.rules ]; then
    echo "Creating udev rules for RealSense devices..."
    sudo tee /etc/udev/rules.d/99-realsense-libusb.rules > /dev/null << 'EOF'
# Intel RealSense D400 series
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b07", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b3a", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b5c", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b64", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b6b", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b6c", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b6d", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b6e", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b6f", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b70", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b71", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b72", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b73", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b74", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b75", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b76", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b77", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b78", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b79", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b7a", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b7b", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b7c", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b7d", MODE="0666", GROUP="plugdev", TAG+="uaccess"
SUBSYSTEM=="usb", ATTRS{idVendor}=="8086", ATTRS{idProduct}=="0b7e", MODE="0666", GROUP="plugdev", TAG+="uaccess"
EOF
fi

# Reload udev rules
sudo udevadm control --reload-rules && sudo udevadm trigger

# Install RealSense tools for testing
sudo apt install -y v4l-utils

# Verify installation
echo "Verifying RealSense installation..."
if command -v realsense-viewer &> /dev/null; then
    echo "RealSense viewer available"
else
    echo "RealSense viewer not available - this may be expected in headless systems"
fi

# Test Python bindings
python3.10 -c "import pyrealsense2 as rs; print(f'RealSense Python bindings available, version: {rs.__version__ if hasattr(rs, \"__version__\") else \"unknown\"}')"

# Create a test script for RealSense functionality
cat > test_realsense.py << 'EOF'
#!/usr/bin/env python3

"""
Test script for Intel RealSense D435i functionality
"""

import pyrealsense2 as rs
import numpy as np
import cv2

def test_realsense():
    print("Testing Intel RealSense D435i connectivity...")

    # Configure depth and color streams
    pipeline = rs.pipeline()
    config = rs.config()

    # Start streaming
    config.enable_stream(rs.stream.depth, 640, 480, rs.format.z16, 30)
    config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)

    try:
        pipeline.start(config)
        print("RealSense camera connected successfully!")

        # Wait for a few frames
        for i in range(10):
            frames = pipeline.wait_for_frames()
            depth_frame = frames.get_depth_frame()
            color_frame = frames.get_color_frame()

            if not depth_frame or not color_frame:
                print("Could not acquire frames.")
                continue

            # Convert images to numpy arrays
            depth_image = np.asanyarray(depth_frame.get_data())
            color_image = np.asanyarray(color_frame.get_data())

            print(f"Frame {i+1}: Depth shape: {depth_image.shape}, Color shape: {color_image.shape}")

        # Stop streaming
        pipeline.stop()
        print("RealSense test completed successfully!")

    except Exception as e:
        print(f"RealSense test failed: {e}")
        # This is expected if no physical camera is connected
        print("Note: This is expected if no RealSense camera is physically connected.")

if __name__ == "__main__":
    test_realsense()
EOF

echo "Intel RealSense D435i setup completed!"
echo "Key components installed:"
echo "- RealSense SDK (librealsense2)"
echo "- RealSense ROS 2 packages (if ROS 2 detected)"
echo "- Python bindings (pyrealsense2)"
echo "- Udev rules for device access"
echo ""
echo "To test RealSense functionality: python3 test_realsense.py"
echo "Note: The test will only succeed if a physical RealSense camera is connected."
echo "For Isaac Sim integration, the camera will be simulated."