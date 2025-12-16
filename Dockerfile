# Use ROS 2 Humble with Ubuntu 22.04 as base image
FROM osrf/ros:humble-desktop

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV ROS_DISTRO=humble

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3-pip \
    python3-dev \
    python3-numpy \
    python3-opencv \
    python3-matplotlib \
    git \
    curl \
    wget \
    build-essential \
    cmake \
    pkg-config \
    libgtk-3-dev \
    libavcodec-dev \
    libavformat-dev \
    libswscale-dev \
    libv4l-dev \
    libxvidcore-dev \
    libx264-dev \
    libjpeg-dev \
    libpng-dev \
    libtiff-dev \
    gfortran \
    openexr \
    libatlas-base-dev \
    python3-dev \
    python3-gdbm \
    python3-pip \
    python3-venv \
    && rm -rf /var/lib/apt/lists/*

# Set up ROS environment
SHELL ["/bin/bash", "-c"]
RUN source /opt/ros/humble/setup.bash

# Create workspace
RUN mkdir -p /workspace/src
WORKDIR /workspace

# Copy package.xml and CMakeLists.txt for ROS dependencies
COPY src/ros2/interfaces/package.xml src/ros2/interfaces/CMakeLists.txt /workspace/src/

# Install ROS dependencies
RUN source /opt/ros/humble/setup.bash && \
    apt-get update && \
    rosdep install --from-paths src --ignore-src -r -y || echo "Some dependencies not found"

# Copy Python requirements
COPY requirements.txt /workspace/
RUN pip3 install --upgrade pip && \
    pip3 install -r requirements.txt || echo "No requirements.txt found"

# Install additional Python packages for AI-Robot Brain
RUN pip3 install \
    opencv-python \
    numpy \
    matplotlib \
    psutil \
    GPUtil \
    pytest \
    pytest-cov \
    flake8 \
    mypy \
    black \
    torch \
    torchvision \
    torchaudio \
    && rm -rf ~/.cache/pip

# Copy source code
COPY . /workspace/

# Set up ROS workspace
RUN source /opt/ros/humble/setup.bash && \
    colcon build --packages-select isaac_sim_interfaces || echo "Building interfaces separately"

# Source ROS environment
RUN echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
RUN echo "source /workspace/install/setup.bash" >> ~/.bashrc

# Create a non-root user for security
RUN useradd -ms /bin/bash robotuser && \
    usermod -aG dialout robotuser
USER robotuser
WORKDIR /home/robotuser/workspace

# Copy the workspace content to user's workspace
COPY --chown=robotuser:robotuser . /home/robotuser/workspace/

# Set up Python path
ENV PYTHONPATH=/home/robotuser/workspace/src:$PYTHONPATH

# Expose ports for ROS communication
EXPOSE 11311 8888

# Default command
CMD ["bash"]