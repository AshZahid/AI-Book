#!/bin/bash

# NVIDIA Jetson Orin Nano Setup Script for Edge Deployment
#
# This script configures the NVIDIA Jetson Orin Nano as the "Brain" of the robotic system.
# It performs system optimization, sets up communication interfaces, configures hardware
# settings, and prepares the system for running Claude Code Agents.
#
# **Academic Focus**: This script follows Q-Level standards with emphasis on
# systematic configuration, reproducible setup, and optimal performance for
# edge robotics applications.

set -e  # Exit immediately if a command exits with a non-zero status

# Script configuration
SCRIPT_NAME=$(basename "$0")
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$(dirname "$SCRIPT_DIR")")"
CONFIG_FILE="$PROJECT_ROOT/deployment/config/jetson_config.yaml"

# Logging function
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] [INFO] $1" | tee -a /tmp/jetson_setup.log
}

error() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] [ERROR] $1" | tee -a /tmp/jetson_setup.log >&2
    exit 1
}

warning() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] [WARNING] $1" | tee -a /tmp/jetson_setup.log >&2
}

# Check if running as root
check_root() {
    if [[ $EUID -ne 0 ]]; then
        error "This script must be run as root. Use 'sudo $0'"
    fi
}

# Check if running on Jetson Orin Nano
check_jetson() {
    if ! [ -f /proc/device-tree/model ]; then
        error "Not running on a Jetson device"
    fi

    local model=$(tr -d '\0' < /proc/device-tree/model)
    if [[ ! "$model" =~ "Orin Nano" ]]; then
        warning "This script is intended for Jetson Orin Nano, detected: $model"
    fi

    log "Running on: $model"
}

# Configure power mode
configure_power_mode() {
    log "Configuring power mode..."

    # Set to MAXN mode for maximum performance
    if [ -f /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor ]; then
        echo "performance" > /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor
        echo "performance" > /sys/devices/system/cpu/cpu1/cpufreq/scaling_governor
        echo "performance" > /sys/devices/system/cpu/cpu2/cpufreq/scaling_governor
        echo "performance" > /sys/devices/system/cpu/cpu3/cpufreq/scaling_governor
        log "CPU scaling governor set to performance mode"
    fi

    # Set to MAXN mode using jetson_clocks if available
    if command -v jetson_clocks &> /dev/null; then
        jetson_clocks
        log "jetson_clocks applied for MAXN mode"
    else
        warning "jetson_clocks command not found, using manual configuration"
    fi
}

# Configure CPU frequency scaling
configure_cpu_freq() {
    log "Configuring CPU frequency scaling..."

    if [ -d /sys/devices/system/cpu/cpufreq/policy0 ]; then
        echo performance > /sys/devices/system/cpu/cpufreq/policy0/scaling_governor
        log "CPU policy 0 governor set to performance"
    fi

    if [ -d /sys/devices/system/cpu/cpufreq/policy1 ]; then
        echo performance > /sys/devices/system/cpu/cpufreq/policy1/scaling_governor
        log "CPU policy 1 governor set to performance"
    fi
}

# Configure GPU
configure_gpu() {
    log "Configuring GPU settings..."

    # Set GPU to maximum performance if available
    if [ -d /sys/class/devfreq/17000000.gv11b ]; then
        echo performance > /sys/class/devfreq/17000000.gv11b/governor
        log "GPU governor set to performance mode"
    fi
}

# Configure memory
configure_memory() {
    log "Configuring memory settings..."

    # Minimize swap usage
    echo 1 > /proc/sys/vm/swappiness
    log "Swappiness set to 1 (minimize swap usage)"

    # Configure transparent hugepages
    if [ -f /sys/kernel/mm/transparent_hugepage/enabled ]; then
        echo never > /sys/kernel/mm/transparent_hugepage/enabled
        log "Transparent hugepages set to never"
    fi
}

# Configure RealSense camera
configure_realsense() {
    log "Configuring RealSense camera..."

    # Check if RealSense is connected
    if lsusb | grep -i intel; then
        log "RealSense camera detected"

        # Load required kernel modules
        modprobe uvcvideo
        log "uvcvideo module loaded"

        # Check if librealsense2 is installed
        if ! command -v realsense-viewer &> /dev/null; then
            warning "librealsense2 not found, install with: sudo apt install librealsense2-dkms librealsense2-utils"
        fi
    else
        warning "RealSense camera not detected"
    fi
}

# Configure network interfaces
configure_network() {
    log "Configuring network interfaces..."

    # Configure Ethernet if available
    if ip link show eth0 &> /dev/null; then
        # Enable jumbo frames if needed
        # ethtool -K eth0 rx-jumbo-frame on 2>/dev/null || true

        # Bring up interface
        ip link set eth0 up
        log "eth0 interface configured and brought up"
    fi

    # Configure WiFi if available
    if ip link show wlan0 &> /dev/null; then
        # Bring up interface
        ip link set wlan0 up
        log "wlan0 interface configured and brought up"
    fi
}

# Configure UART/Serial ports
configure_serial() {
    log "Configuring serial ports..."

    # Enable UART interfaces
    for uart in /dev/ttyTHS*; do
        if [ -e "$uart" ]; then
            log "Configuring serial port: $uart"
            # Set appropriate permissions
            chmod 666 "$uart"
        fi
    done

    # Configure additional UART if available
    if [ -e /dev/ttyS0 ]; then
        chmod 666 /dev/ttyS0
        log "ttyS0 configured"
    fi
}

# Install required packages
install_packages() {
    log "Installing required packages..."

    apt update

    # Install development tools
    apt install -y \
        build-essential \
        cmake \
        git \
        python3-dev \
        python3-pip \
        python3-venv \
        libhdf5-dev \
        libhdf5-serial-dev \
        libhdf5-103 \
        libqtgui4 \
        libqtwebkit4 \
        libqt4-test \
        python3-pyqt5 \
        libatlas-base-dev \
        libjasper-dev \
        libqtgui4 \
        libqt4-test

    # Install ROS 2 dependencies
    apt install -y \
        python3-rosdep \
        python3-rosinstall \
        python3-rosinstall-generator \
        python3-wstool \
        build-essential

    # Install additional utilities
    apt install -y \
        htop \
        iotop \
        iftop \
        nethogs \
        usbutils \
        lm-sensors \
        jetson-stats

    log "Required packages installed"
}

# Configure system services
configure_services() {
    log "Configuring system services..."

    # Enable and start jetson stats
    systemctl enable jetson_stats 2>/dev/null || true
    systemctl start jetson_stats 2>/dev/null || true
    log "jetson_stats service configured"

    # Configure firewall if ufw is available
    if command -v ufw &> /dev/null; then
        ufw --force enable
        ufw default deny incoming
        ufw default allow outgoing
        ufw allow 22/tcp  # SSH
        ufw allow 5555/tcp  # Robot communication
        ufw allow 8080/tcp  # Web interface
        log "Firewall configured"
    fi
}

# Create system directories
create_directories() {
    log "Creating system directories..."

    # Create log directories
    mkdir -p /var/log/jetson
    chown root:root /var/log/jetson
    chmod 755 /var/log/jetson

    # Create robot brain directories
    mkdir -p /opt/robot-brain/{bin,lib,config,logs,agents}
    chown root:root /opt/robot-brain
    chmod 755 /opt/robot-brain

    # Create agent directories
    mkdir -p /opt/robot-brain/agents/{vslam,manipulation,common}
    chown root:root /opt/robot-brain/agents
    chmod 755 /opt/robot-brain/agents

    log "System directories created"
}

# Configure system limits
configure_limits() {
    log "Configuring system limits..."

    # Add limits to /etc/security/limits.conf
    cat >> /etc/security/limits.conf << 'EOF'

# Robot Brain system limits
* soft nofile 65536
* hard nofile 65536
* soft nproc 32768
* hard nproc 32768
EOF

    log "System limits configured"
}

# Configure thermal management
configure_thermal() {
    log "Configuring thermal management..."

    # Check if jetson_clocks thermal settings are available
    if command -v jetson_clocks &> /dev/null; then
        log "Thermal management handled by jetson_clocks"
    else
        # Configure thermal zones manually if needed
        log "Manual thermal configuration needed"
    fi
}

# Main setup function
main() {
    log "Starting NVIDIA Jetson Orin Nano configuration..."
    log "Script: $SCRIPT_NAME"
    log "Config file: $CONFIG_FILE"

    check_root
    check_jetson
    configure_power_mode
    configure_cpu_freq
    configure_gpu
    configure_memory
    configure_realsense
    configure_network
    configure_serial
    install_packages
    configure_services
    create_directories
    configure_limits
    configure_thermal

    log "NVIDIA Jetson Orin Nano configuration completed successfully!"
    log "System is now optimized for robot brain operations."
    log "Please reboot the system for all changes to take effect: sudo reboot"
}

# Run main function
main "$@"