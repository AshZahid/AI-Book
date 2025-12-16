"""
Claude Code Agent Deployment System for NVIDIA Jetson Orin Nano.

This module implements the deployment mechanisms for Claude Code Agents
on the NVIDIA Jetson Orin Nano platform. The system handles agent packaging,
installation, configuration, and lifecycle management for edge robotics applications.

**Academic Focus**: This implementation follows Q-Level standards with emphasis on
secure deployment, resource management, and reliable agent operation in
edge computing environments.
"""

import asyncio
import os
import json
import yaml
import shutil
import subprocess
import zipfile
import tempfile
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import logging
import hashlib
import time
from datetime import datetime

from src.common.agent_framework.base_agent import BaseAgent, AgentConfig
from src.common.agent_framework.skill_registry import SkillRegistry
from src.jetson.edge_stack.communication_protocols import JetsonCommunicationManager


class AgentDeploymentStatus(Enum):
    """
    Enumeration for agent deployment statuses.
    """
    PENDING = "pending"
    INSTALLING = "installing"
    INSTALLED = "installed"
    CONFIGURING = "configuring"
    RUNNING = "running"
    STOPPED = "stopped"
    FAILED = "failed"
    UNINSTALLING = "uninstalling"
    UNINSTALLED = "uninstalled"


class AgentType(Enum):
    """
    Enumeration for different types of agents.
    """
    VSLAM = "vslam"
    MANIPULATION = "manipulation"
    NAVIGATION = "navigation"
    PLANNING = "planning"
    COMMUNICATION = "communication"
    UTILITY = "utility"


@dataclass
class AgentDeploymentConfig:
    """
    Data class for agent deployment configuration.
    """
    agent_id: str
    agent_type: AgentType
    package_path: str
    config_file: str
    dependencies: List[str]
    resource_requirements: Dict[str, Any]
    start_on_boot: bool = False
    auto_restart: bool = True
    max_restart_attempts: int = 3
    restart_delay: float = 5.0
    environment: Dict[str, str] = None

    def __post_init__(self):
        if self.environment is None:
            self.environment = {}


class AgentDeployer:
    """
    Agent Deployment System for NVIDIA Jetson Orin Nano.

    This class manages the complete lifecycle of Claude Code Agents on the
    Jetson platform, including deployment, configuration, monitoring, and
    lifecycle management.

    **Academic Focus**: The implementation emphasizes secure deployment,
    resource management, and reliable operation of agents in resource-constrained
    edge computing environments.
    """

    def __init__(self, base_path: str = "/opt/robot-brain/agents"):
        """
        Initialize the agent deployment system.

        Args:
            base_path: Base path for agent deployment
        """
        self.base_path = Path(base_path)
        self.agents_path = self.base_path / "deployed"
        self.packages_path = self.base_path / "packages"
        self.configs_path = self.base_path / "configs"
        self.logs_path = self.base_path / "logs"

        self._logger = logging.getLogger(self.__class__.__name__)
        self._active_agents: Dict[str, BaseAgent] = {}
        self._agent_processes: Dict[str, subprocess.Popen] = {}
        self._agent_configs: Dict[str, AgentDeploymentConfig] = {}

        self._ensure_directories()
        self._communication_manager = None

    def _ensure_directories(self):
        """Ensure all required directories exist."""
        for path in [self.base_path, self.agents_path, self.packages_path,
                     self.configs_path, self.logs_path]:
            path.mkdir(parents=True, exist_ok=True)
            self._logger.debug(f"Ensured directory exists: {path}")

    def _calculate_file_hash(self, file_path: str) -> str:
        """
        Calculate SHA-256 hash of a file for integrity verification.

        Args:
            file_path: Path to the file

        Returns:
            SHA-256 hash of the file
        """
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()

    def _validate_agent_package(self, package_path: str) -> bool:
        """
        Validate an agent package for integrity and compatibility.

        Args:
            package_path: Path to the agent package

        Returns:
            True if package is valid, False otherwise
        """
        try:
            # Check if file exists
            if not os.path.exists(package_path):
                self._logger.error(f"Package file does not exist: {package_path}")
                return False

            # Calculate and log file hash
            file_hash = self._calculate_file_hash(package_path)
            self._logger.debug(f"Package hash: {file_hash}")

            # Validate file extension
            if not package_path.endswith(('.zip', '.tar.gz', '.whl')):
                self._logger.error(f"Unsupported package format: {package_path}")
                return False

            # For ZIP packages, validate structure
            if package_path.endswith('.zip'):
                with zipfile.ZipFile(package_path, 'r') as zip_file:
                    # Check for required files
                    file_list = zip_file.namelist()
                    if 'agent.py' not in file_list and 'main.py' not in file_list:
                        self._logger.error(f"Missing required agent file in package: {package_path}")
                        return False

                    # Check for configuration
                    config_files = [f for f in file_list if f.endswith('.yaml') or f.endswith('.json')]
                    if not config_files:
                        self._logger.warning(f"No configuration files found in package: {package_path}")

            return True

        except Exception as e:
            self._logger.error(f"Error validating agent package: {e}")
            return False

    def _extract_agent_package(self, package_path: str, extract_to: str) -> bool:
        """
        Extract an agent package to the specified directory.

        Args:
            package_path: Path to the agent package
            extract_to: Directory to extract to

        Returns:
            True if extraction is successful, False otherwise
        """
        try:
            if package_path.endswith('.zip'):
                with zipfile.ZipFile(package_path, 'r') as zip_file:
                    zip_file.extractall(extract_to)
            elif package_path.endswith('.tar.gz'):
                import tarfile
                with tarfile.open(package_path, 'r:gz') as tar_file:
                    tar_file.extractall(extract_to)
            else:
                self._logger.error(f"Unsupported package format: {package_path}")
                return False

            self._logger.info(f"Package extracted to: {extract_to}")
            return True

        except Exception as e:
            self._logger.error(f"Error extracting agent package: {e}")
            return False

    def _install_dependencies(self, requirements: List[str]) -> bool:
        """
        Install required dependencies for an agent.

        Args:
            requirements: List of package requirements

        Returns:
            True if installation is successful, False otherwise
        """
        try:
            if not requirements:
                return True

            # Create requirements file
            with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as req_file:
                for req in requirements:
                    req_file.write(f"{req}\n")
                req_file_path = req_file.name

            try:
                # Install dependencies using pip
                result = subprocess.run([
                    'pip', 'install', '-r', req_file_path
                ], capture_output=True, text=True, timeout=300)  # 5 minute timeout

                if result.returncode != 0:
                    self._logger.error(f"Dependency installation failed: {result.stderr}")
                    return False

                self._logger.info("Dependencies installed successfully")
                return True

            finally:
                os.unlink(req_file_path)

        except subprocess.TimeoutExpired:
            self._logger.error("Dependency installation timed out")
            return False
        except Exception as e:
            self._logger.error(f"Error installing dependencies: {e}")
            return False

    async def deploy_agent(self, deployment_config: AgentDeploymentConfig) -> bool:
        """
        Deploy an agent to the Jetson platform.

        This method handles the complete deployment process including
        validation, installation, configuration, and initial startup.

        Args:
            deployment_config: Configuration for the agent deployment

        Returns:
            True if deployment is successful, False otherwise
        """
        self._logger.info(f"Starting deployment of agent: {deployment_config.agent_id}")

        try:
            # Validate deployment configuration
            if not self._validate_agent_package(deployment_config.package_path):
                self._logger.error(f"Package validation failed for agent: {deployment_config.agent_id}")
                return False

            # Create agent directory
            agent_dir = self.agents_path / deployment_config.agent_id
            if agent_dir.exists():
                self._logger.warning(f"Agent directory already exists: {agent_dir}")
                shutil.rmtree(agent_dir)

            agent_dir.mkdir(parents=True, exist_ok=True)

            # Extract agent package
            if not self._extract_agent_package(deployment_config.package_path, str(agent_dir)):
                self._logger.error(f"Package extraction failed for agent: {deployment_config.agent_id}")
                return False

            # Install dependencies
            if not self._install_dependencies(deployment_config.dependencies):
                self._logger.error(f"Dependency installation failed for agent: {deployment_config.agent_id}")
                return False

            # Copy configuration file
            if os.path.exists(deployment_config.config_file):
                config_dest = self.configs_path / f"{deployment_config.agent_id}.yaml"
                shutil.copy2(deployment_config.config_file, config_dest)
                self._logger.info(f"Configuration copied to: {config_dest}")

            # Register agent configuration
            self._agent_configs[deployment_config.agent_id] = deployment_config

            self._logger.info(f"Agent deployed successfully: {deployment_config.agent_id}")
            return True

        except Exception as e:
            self._logger.error(f"Error deploying agent {deployment_config.agent_id}: {e}")
            return False

    async def configure_agent(self, agent_id: str, config_updates: Dict[str, Any]) -> bool:
        """
        Configure an already deployed agent with new parameters.

        Args:
            agent_id: ID of the agent to configure
            config_updates: Configuration updates to apply

        Returns:
            True if configuration is successful, False otherwise
        """
        try:
            # Load existing configuration
            config_file = self.configs_path / f"{agent_id}.yaml"
            if not config_file.exists():
                self._logger.error(f"Configuration file not found: {config_file}")
                return False

            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)

            # Apply updates
            for key, value in config_updates.items():
                config[key] = value

            # Save updated configuration
            with open(config_file, 'w') as f:
                yaml.dump(config, f)

            self._logger.info(f"Agent configured: {agent_id}")
            return True

        except Exception as e:
            self._logger.error(f"Error configuring agent {agent_id}: {e}")
            return False

    async def start_agent(self, agent_id: str) -> bool:
        """
        Start a deployed agent.

        Args:
            agent_id: ID of the agent to start

        Returns:
            True if start is successful, False otherwise
        """
        try:
            if agent_id in self._active_agents:
                self._logger.warning(f"Agent already running: {agent_id}")
                return True

            # Get agent configuration
            if agent_id not in self._agent_configs:
                self._logger.error(f"Agent configuration not found: {agent_id}")
                return False

            config = self._agent_configs[agent_id]

            # Load agent configuration
            agent_config_file = self.configs_path / f"{agent_id}.yaml"
            if agent_config_file.exists():
                with open(agent_config_file, 'r') as f:
                    agent_config_data = yaml.safe_load(f)

                # Create agent config object
                agent_config = AgentConfig(**agent_config_data.get('agent', {}))
            else:
                agent_config = AgentConfig(name=agent_id)

            # Create and start agent
            agent = BaseAgent(agent_config)
            self._active_agents[agent_id] = agent

            # Start agent execution in background
            asyncio.create_task(self._run_agent(agent, agent_id))

            self._logger.info(f"Agent started: {agent_id}")
            return True

        except Exception as e:
            self._logger.error(f"Error starting agent {agent_id}: {e}")
            return False

    async def _run_agent(self, agent: BaseAgent, agent_id: str):
        """
        Internal method to run an agent in the background.

        Args:
            agent: Agent instance to run
            agent_id: ID of the agent
        """
        try:
            # Run the agent
            await agent.run()
        except Exception as e:
            self._logger.error(f"Agent {agent_id} execution error: {e}")
        finally:
            # Remove from active agents
            if agent_id in self._active_agents:
                del self._active_agents[agent_id]

    async def stop_agent(self, agent_id: str) -> bool:
        """
        Stop a running agent.

        Args:
            agent_id: ID of the agent to stop

        Returns:
            True if stop is successful, False otherwise
        """
        try:
            if agent_id not in self._active_agents:
                self._logger.warning(f"Agent not running: {agent_id}")
                return True

            agent = self._active_agents[agent_id]
            agent.terminate()

            # Remove from active agents
            del self._active_agents[agent_id]

            self._logger.info(f"Agent stopped: {agent_id}")
            return True

        except Exception as e:
            self._logger.error(f"Error stopping agent {agent_id}: {e}")
            return False

    async def uninstall_agent(self, agent_id: str) -> bool:
        """
        Uninstall an agent from the Jetson platform.

        Args:
            agent_id: ID of the agent to uninstall

        Returns:
            True if uninstallation is successful, False otherwise
        """
        try:
            # Stop agent if running
            if agent_id in self._active_agents:
                await self.stop_agent(agent_id)

            # Remove agent directory
            agent_dir = self.agents_path / agent_id
            if agent_dir.exists():
                shutil.rmtree(agent_dir)
                self._logger.info(f"Agent directory removed: {agent_dir}")

            # Remove configuration file
            config_file = self.configs_path / f"{agent_id}.yaml"
            if config_file.exists():
                config_file.unlink()
                self._logger.info(f"Agent configuration removed: {config_file}")

            # Remove from configurations
            if agent_id in self._agent_configs:
                del self._agent_configs[agent_id]

            self._logger.info(f"Agent uninstalled: {agent_id}")
            return True

        except Exception as e:
            self._logger.error(f"Error uninstalling agent {agent_id}: {e}")
            return False

    def get_agent_status(self, agent_id: str) -> AgentDeploymentStatus:
        """
        Get the deployment status of an agent.

        Args:
            agent_id: ID of the agent

        Returns:
            Current deployment status of the agent
        """
        if agent_id in self._active_agents:
            return AgentDeploymentStatus.RUNNING
        elif agent_id in self._agent_configs:
            return AgentDeploymentStatus.STOPPED
        else:
            return AgentDeploymentStatus.UNINSTALLED

    def list_deployed_agents(self) -> List[str]:
        """
        List all deployed agents.

        Returns:
            List of agent IDs that are deployed
        """
        return list(self._agent_configs.keys())

    async def deploy_vslam_agent(self, package_path: str, config_path: str) -> bool:
        """
        Deploy the VSLAM agent with specific configuration.

        Args:
            package_path: Path to the VSLAM agent package
            config_path: Path to the VSLAM agent configuration

        Returns:
            True if deployment is successful, False otherwise
        """
        vslam_config = AgentDeploymentConfig(
            agent_id="vslam_agent",
            agent_type=AgentType.VSLAM,
            package_path=package_path,
            config_file=config_path,
            dependencies=[
                "numpy",
                "opencv-python",
                "pyrealsense2",
                "torch",
                "torchvision"
            ],
            resource_requirements={
                "cpu": 30.0,  # Percentage of CPU
                "memory": 2048,  # MB
                "gpu_memory": 2048  # MB
            },
            start_on_boot=True,
            auto_restart=True
        )

        return await self.deploy_agent(vslam_config)

    async def deploy_manipulation_agent(self, package_path: str, config_path: str) -> bool:
        """
        Deploy the manipulation agent with specific configuration.

        Args:
            package_path: Path to the manipulation agent package
            config_path: Path to the manipulation agent configuration

        Returns:
            True if deployment is successful, False otherwise
        """
        manipulation_config = AgentDeploymentConfig(
            agent_id="manipulation_agent",
            agent_type=AgentType.MANIPULATION,
            package_path=package_path,
            config_file=config_path,
            dependencies=[
                "numpy",
                "scipy",
                "pybullet",
                "transforms3d",
                "control"
            ],
            resource_requirements={
                "cpu": 25.0,  # Percentage of CPU
                "memory": 1536,  # MB
                "gpu_memory": 1024  # MB
            },
            start_on_boot=True,
            auto_restart=True
        )

        return await self.deploy_agent(manipulation_config)

    async def setup_system_services(self) -> bool:
        """
        Set up system services for agent management.

        Returns:
            True if setup is successful, False otherwise
        """
        try:
            # Create systemd service file for agent manager
            service_content = f"""[Unit]
Description=Claude Code Agent Manager
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory={self.base_path}
ExecStart=/usr/bin/python3 -m src.jetson.deployment.deploy_agent --start-manager
Restart=always
RestartSec=5
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
"""

            service_file = "/etc/systemd/system/robot-agent-manager.service"
            with open(service_file, 'w') as f:
                f.write(service_content)

            # Reload systemd and enable service
            subprocess.run(['systemctl', 'daemon-reload'], check=True)
            subprocess.run(['systemctl', 'enable', 'robot-agent-manager.service'], check=True)

            self._logger.info("System services configured successfully")
            return True

        except Exception as e:
            self._logger.error(f"Error setting up system services: {e}")
            return False

    async def monitor_agents(self) -> None:
        """
        Monitor deployed agents and handle lifecycle events.
        """
        while True:
            try:
                # Check agent health
                for agent_id in self.list_deployed_agents():
                    status = self.get_agent_status(agent_id)
                    if status == AgentDeploymentStatus.RUNNING:
                        # Perform health check
                        # In a real implementation, this would check if agent is responsive
                        pass
                    elif status == AgentDeploymentStatus.FAILED:
                        # Handle failed agent
                        if agent_id in self._agent_configs:
                            config = self._agent_configs[agent_id]
                            if config.auto_restart:
                                await self.start_agent(agent_id)

                # Wait before next check
                await asyncio.sleep(10)  # 10 seconds

            except Exception as e:
                self._logger.error(f"Error in agent monitoring: {e}")
                await asyncio.sleep(5)  # 5 seconds on error


# Deployment manager class
class JetsonAgentDeploymentManager:
    """
    Jetson Agent Deployment Manager for Edge Robotics.

    This class provides a high-level interface for managing agent deployments
    on the Jetson platform, including orchestration of multiple agents and
    system integration.

    **Academic Focus**: The implementation emphasizes system orchestration,
    resource management, and multi-agent coordination for edge robotics applications.
    """

    def __init__(self):
        """
        Initialize the Jetson agent deployment manager.
        """
        self._logger = logging.getLogger(self.__class__.__name__)
        self._deployer = AgentDeployer()
        self._communication_manager = None

    async def initialize(self, comm_manager: Optional['JetsonCommunicationManager'] = None) -> bool:
        """
        Initialize the deployment manager with communication capabilities.

        Args:
            comm_manager: Communication manager instance

        Returns:
            True if initialization is successful, False otherwise
        """
        try:
            self._communication_manager = comm_manager
            self._logger.info("Jetson agent deployment manager initialized")
            return True
        except Exception as e:
            self._logger.error(f"Error initializing deployment manager: {e}")
            return False

    async def deploy_robot_brain_stack(self,
                                     vslam_package: str,
                                     vslam_config: str,
                                     manipulation_package: str,
                                     manipulation_config: str) -> bool:
        """
        Deploy the complete robot brain stack including VSLAM and manipulation agents.

        Args:
            vslam_package: Path to VSLAM agent package
            vslam_config: Path to VSLAM agent configuration
            manipulation_package: Path to manipulation agent package
            manipulation_config: Path to manipulation agent configuration

        Returns:
            True if deployment is successful, False otherwise
        """
        try:
            self._logger.info("Starting robot brain stack deployment...")

            # Deploy VSLAM agent
            vslam_success = await self._deployer.deploy_vslam_agent(vslam_package, vslam_config)
            if not vslam_success:
                self._logger.error("VSLAM agent deployment failed")
                return False

            # Deploy manipulation agent
            manipulation_success = await self._deployer.deploy_manipulation_agent(
                manipulation_package, manipulation_config
            )
            if not manipulation_success:
                self._logger.error("Manipulation agent deployment failed")
                return False

            # Configure agents for coordinated operation
            await self._deployer.configure_agent("vslam_agent", {
                "communication_enabled": True,
                "coordination_enabled": True
            })

            await self._deployer.configure_agent("manipulation_agent", {
                "communication_enabled": True,
                "coordination_enabled": True,
                "vslam_integration": True
            })

            # Start agents
            vslam_start = await self._deployer.start_agent("vslam_agent")
            manipulation_start = await self._deployer.start_agent("manipulation_agent")

            if not (vslam_start and manipulation_start):
                self._logger.error("Failed to start deployed agents")
                return False

            self._logger.info("Robot brain stack deployed and started successfully")
            return True

        except Exception as e:
            self._logger.error(f"Error deploying robot brain stack: {e}")
            return False

    async def update_agent(self, agent_id: str, new_package_path: str) -> bool:
        """
        Update an existing agent with a new package.

        Args:
            agent_id: ID of the agent to update
            new_package_path: Path to the new agent package

        Returns:
            True if update is successful, False otherwise
        """
        try:
            # Get current configuration
            if agent_id not in self._deployer._agent_configs:
                self._logger.error(f"Agent not found: {agent_id}")
                return False

            current_config = self._deployer._agent_configs[agent_id]

            # Stop current agent
            await self._deployer.stop_agent(agent_id)

            # Create new deployment config with updated package
            new_config = AgentDeploymentConfig(
                agent_id=current_config.agent_id,
                agent_type=current_config.agent_type,
                package_path=new_package_path,
                config_file=current_config.config_file,
                dependencies=current_config.dependencies,
                resource_requirements=current_config.resource_requirements,
                start_on_boot=current_config.start_on_boot,
                auto_restart=current_config.auto_restart
            )

            # Deploy updated agent
            success = await self._deployer.deploy_agent(new_config)
            if success:
                # Start updated agent
                await self._deployer.start_agent(agent_id)

            return success

        except Exception as e:
            self._logger.error(f"Error updating agent {agent_id}: {e}")
            return False

    def get_deployment_summary(self) -> Dict[str, Any]:
        """
        Get a summary of the current deployment status.

        Returns:
            Dictionary containing deployment summary information
        """
        try:
            deployed_agents = self._deployer.list_deployed_agents()
            summary = {
                "total_agents": len(deployed_agents),
                "agents": {},
                "timestamp": datetime.now().isoformat()
            }

            for agent_id in deployed_agents:
                status = self._deployer.get_agent_status(agent_id)
                summary["agents"][agent_id] = {
                    "status": status.value,
                    "type": self._deployer._agent_configs[agent_id].agent_type.value,
                    "start_on_boot": self._deployer._agent_configs[agent_id].start_on_boot
                }

            return summary

        except Exception as e:
            self._logger.error(f"Error getting deployment summary: {e}")
            return {"error": str(e)}


# Urdu Translation Ready Definitions for Deployment System
URDU_TRANSLATION_DEFINITIONS = {
    "Agent Deployment": "ایجنٹ ڈیپلائمنٹ",
    "Jetson Orin Nano": "جیٹسون اورن نینو",
    "Agent Management": "ایجنٹ مینجمنٹ",
    "Deployment System": "ڈیپلائمنٹ سسٹم",
    "Lifecycle Management": "لائف سائیکل مینجمنٹ",
    "Resource Management": "ریسورس مینجمنٹ",
    "System Orchestration": "سسٹم آرکیسٹریشن",
    "Multi-Agent Coordination": "ملٹی ایجنٹ کوآرڈینیشن",
    "Agent Configuration": "ایجنٹ کنفیگریشن",
    "Secure Deployment": "سیکیور ڈیپلائمنٹ"
}


# Main execution function
async def main():
    """
    Main function for agent deployment system.
    """
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Initialize deployment manager
    deployment_manager = JetsonAgentDeploymentManager()
    await deployment_manager.initialize()

    # Example deployment (in real usage, paths would be provided)
    # await deployment_manager.deploy_robot_brain_stack(
    #     vslam_package="/path/to/vslam_agent.zip",
    #     vslam_config="/path/to/vslam_config.yaml",
    #     manipulation_package="/path/to/manipulation_agent.zip",
    #     manipulation_config="/path/to/manipulation_config.yaml"
    # )

    # Get deployment summary
    summary = deployment_manager.get_deployment_summary()
    print("Deployment Summary:", json.dumps(summary, indent=2))


if __name__ == "__main__":
    asyncio.run(main())