#!/bin/bash

# Isaac Sim Environment Variables Setup Script
# This script sets up the necessary environment variables for Isaac Sim integration

echo "Setting up Isaac Sim environment variables..."

# Define the Isaac Sim installation path
ISAAC_SIM_PATH="$HOME/.nvidia-omniverse/isaac-sim/isaac-sim-2023.1.1"

# Check if Isaac Sim directory exists
if [ -d "$ISAAC_SIM_PATH" ]; then
    echo "Isaac Sim directory found at: $ISAAC_SIM_PATH"

    # Export Isaac Sim environment variables
    export ISAACSIM_PATH="$ISAAC_SIM_PATH"
    export ISAACSIM_PYTHON_PATH="$ISAAC_SIM_PATH/python"
    export PYTHONPATH="$ISAAC_SIM_PATH/python:$PYTHONPATH"
    export PATH="$ISAAC_SIM_PATH/python/bin:$PATH"

    # Additional Isaac Sim specific environment variables
    export ISAACSIM_NVIDIA_ENABLED="1"
    export ISAACSIM_HEADLESS="0"  # Set to 1 for headless mode

    # Omniverse environment variables
    export OMNI_SERVER_URL="http://127.0.0.1:8080"

    echo "ISAACSIM_PATH set to: $ISAACSIM_PATH"
    echo "PYTHONPATH updated to include Isaac Sim path"
    echo "Environment variables set successfully!"

    # Add to bashrc for persistence (if not already present)
    if ! grep -q "ISAACSIM_PATH" ~/.bashrc; then
        echo "" >> ~/.bashrc
        echo "# Isaac Sim Environment Variables" >> ~/.bashrc
        echo "export ISAACSIM_PATH=\"$ISAAC_SIM_PATH\"" >> ~/.bashrc
        echo "export ISAACSIM_PYTHON_PATH=\"\$ISAACSIM_PATH/python\"" >> ~/.bashrc
        echo "export PYTHONPATH=\"\$ISAACSIM_PATH/python:\$PYTHONPATH\"" >> ~/.bashrc
        echo "export PATH=\"\$ISAACSIM_PATH/python/bin:\$PATH\"" >> ~/.bashrc
        echo "export ISAACSIM_NVIDIA_ENABLED=\"1\"" >> ~/.bashrc
        echo "export ISAACSIM_HEADLESS=\"0\"" >> ~/.bashrc
        echo "export OMNI_SERVER_URL=\"http://127.0.0.1:8080\"" >> ~/.bashrc
        echo "Isaac Sim environment variables added to ~/.bashrc"
    else
        echo "Isaac Sim environment variables already in ~/.bashrc"
    fi

    # Create a setup script for Isaac Sim environment
    cat > isaac_sim_env_setup.sh << 'EOF'
#!/bin/bash
# Isaac Sim Environment Setup Script

# Define the Isaac Sim installation path
ISAAC_SIM_PATH="$HOME/.nvidia-omniverse/isaac-sim/isaac-sim-2023.1.1"

# Export Isaac Sim environment variables
export ISAACSIM_PATH="$ISAAC_SIM_PATH"
export ISAACSIM_PYTHON_PATH="$ISAAC_SIM_PATH/python"
export PYTHONPATH="$ISAAC_SIM_PATH/python:$PYTHONPATH"
export PATH="$ISAAC_SIM_PATH/python/bin:$PATH"

# Additional Isaac Sim specific environment variables
export ISAACSIM_NVIDIA_ENABLED="1"
export ISAACSIM_HEADLESS="0"  # Set to 1 for headless mode

# Omniverse environment variables
export OMNI_SERVER_URL="http://127.0.0.1:8080"

echo "Isaac Sim environment variables set:"
echo "  ISAACSIM_PATH: $ISAACSIM_PATH"
echo "  PYTHONPATH: $PYTHONPATH"
echo "  PATH: $PATH"
EOF

    chmod +x isaac_sim_env_setup.sh
    echo "Created isaac_sim_env_setup.sh for easy environment setup"

else
    echo "Warning: Isaac Sim directory not found at $ISAAC_SIM_PATH"
    echo "Please install Isaac Sim first using the setup instructions in setup_isaac_sim.sh"
    echo "For now, setting up environment variables to a potential installation path..."

    # Create a template setup script
    cat > isaac_sim_env_setup.sh << 'EOF'
#!/bin/bash
# Isaac Sim Environment Setup Script
# Note: Update ISAACSIM_PATH to match your Isaac Sim installation

# Define the Isaac Sim installation path (UPDATE THIS AS NEEDED)
ISAAC_SIM_PATH="/path/to/your/isaac-sim"

if [ ! -d "$ISAAC_SIM_PATH" ]; then
    echo "Error: Isaac Sim directory not found at $ISAAC_SIM_PATH"
    echo "Please update ISAAC_SIM_PATH in this script to match your Isaac Sim installation"
    exit 1
fi

# Export Isaac Sim environment variables
export ISAACSIM_PATH="$ISAAC_SIM_PATH"
export ISAACSIM_PYTHON_PATH="$ISAAC_SIM_PATH/python"
export PYTHONPATH="$ISAAC_SIM_PATH/python:$PYTHONPATH"
export PATH="$ISAAC_SIM_PATH/python/bin:$PATH"

# Additional Isaac Sim specific environment variables
export ISAACSIM_NVIDIA_ENABLED="1"
export ISAACSIM_HEADLESS="0"  # Set to 1 for headless mode

# Omniverse environment variables
export OMNI_SERVER_URL="http://127.0.0.1:8080"

echo "Isaac Sim environment variables set:"
echo "  ISAACSIM_PATH: $ISAACSIM_PATH"
echo "  PYTHONPATH: $PYTHONPATH"
echo "  PATH: $PATH"
EOF

    chmod +x isaac_sim_env_setup.sh
    echo "Created template isaac_sim_env_setup.sh - update the path to match your installation"
fi

echo ""
echo "Environment setup completed!"
echo "To activate the environment in your current session, run: source isaac_sim_env_setup.sh"
echo "Environment variables have been added to ~/.bashrc for future sessions."