"""
Base Agent Class for Isaac Sim VSLAM Agents.

This module defines the foundational BaseAgent class that all specialized agents
in the Isaac Sim environment will inherit from. The class provides common
functionality for initialization, termination, skill management, and lifecycle
management for AI agents operating in the Isaac Sim environment.

**Academic Focus**: This implementation follows Q-Level standards with emphasis
on modularity, extensibility, and clear separation of concerns between agent
lifecycle management, skill execution, and environmental interaction.
"""

import asyncio
import logging
import sys
import signal
import time
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
from enum import Enum

import yaml


class AgentState(Enum):
    """
    Enumeration representing the possible states of an agent.

    These states define the lifecycle of an agent and determine what operations
    are valid at any given time.
    """
    INITIALIZING = "initializing"
    READY = "ready"
    RUNNING = "running"
    PAUSED = "paused"
    ERROR = "error"
    TERMINATING = "terminating"
    TERMINATED = "terminated"


@dataclass
class AgentConfig:
    """
    Data class for agent configuration parameters.

    This class encapsulates all configuration parameters that can be loaded
    from YAML files and used to customize agent behavior without code changes.
    """
    name: str = "default_agent"
    description: str = "Default agent configuration"
    skills: List[str] = None
    max_execution_time: float = 300.0  # 5 minutes default
    heartbeat_interval: float = 1.0
    enable_logging: bool = True
    log_level: str = "INFO"
    environment_config: Dict[str, Any] = None

    def __post_init__(self):
        if self.skills is None:
            self.skills = []
        if self.environment_config is None:
            self.environment_config = {}


class BaseAgent(ABC):
    """
    Abstract base class for all agents in the Isaac Sim VSLAM system.

    This class provides the fundamental structure and lifecycle management for
    agents operating in the Isaac Sim environment. It handles initialization,
    skill registration, configuration loading, and proper termination.

    **Academic Focus**: The implementation emphasizes clean architecture with
    clear separation between agent lifecycle management, skill execution, and
    environmental interaction.
    """

    def __init__(self, config: Optional[AgentConfig] = None):
        """
        Initialize the base agent with the given configuration.

        Args:
            config: Agent configuration object containing parameters for
                   initialization. If None, default configuration is used.
        """
        self._config = config or AgentConfig()
        self._state = AgentState.INITIALIZING
        self._skills = {}
        self._logger = None
        self._start_time = None
        self._heartbeat_task = None
        self._event_loop = None

        # Initialize logging
        self._setup_logging()

        # Set up signal handlers for graceful shutdown
        self._setup_signal_handlers()

        # Log initialization
        self.logger.info(f"Agent '{self._config.name}' initialized in {self._state.value} state")

        # Set state to READY after initialization
        self._state = AgentState.READY

    def _setup_logging(self):
        """Set up the logging system for the agent."""
        # Create logger
        self._logger = logging.getLogger(self._config.name)
        self._logger.setLevel(getattr(logging, self._config.log_level.upper()))

        # Create console handler if logging is enabled
        if self._config.enable_logging:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(getattr(logging, self._config.log_level.upper()))

            # Create formatter
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            console_handler.setFormatter(formatter)

            # Add handler to logger
            self._logger.addHandler(console_handler)

    def _setup_signal_handlers(self):
        """Set up signal handlers for graceful shutdown."""
        def signal_handler(signum, frame):
            self.logger.info(f"Received signal {signum}, initiating graceful shutdown...")
            self.terminate()

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

    @property
    def config(self) -> AgentConfig:
        """Get the agent's configuration."""
        return self._config

    @property
    def state(self) -> AgentState:
        """Get the current state of the agent."""
        return self._state

    @property
    def logger(self) -> logging.Logger:
        """Get the agent's logger."""
        return self._logger

    @property
    def skills(self) -> Dict[str, Callable]:
        """Get the registered skills dictionary."""
        return self._skills.copy()

    def register_skill(self, name: str, skill_func: Callable) -> None:
        """
        Register a skill with the agent.

        Args:
            name: Name of the skill
            skill_func: Callable function implementing the skill
        """
        if name in self._skills:
            self.logger.warning(f"Skill '{name}' already registered, overwriting")

        self._skills[name] = skill_func
        self.logger.info(f"Skill '{name}' registered successfully")

    def unregister_skill(self, name: str) -> bool:
        """
        Unregister a skill from the agent.

        Args:
            name: Name of the skill to unregister

        Returns:
            True if skill was successfully unregistered, False otherwise
        """
        if name in self._skills:
            del self._skills[name]
            self.logger.info(f"Skill '{name}' unregistered")
            return True
        else:
            self.logger.warning(f"Skill '{name}' not found for unregistration")
            return False

    def get_skill(self, name: str) -> Optional[Callable]:
        """
        Get a registered skill by name.

        Args:
            name: Name of the skill to retrieve

        Returns:
            The skill function if found, None otherwise
        """
        return self._skills.get(name)

    def execute_skill(self, name: str, *args, **kwargs) -> Any:
        """
        Execute a registered skill by name.

        Args:
            name: Name of the skill to execute
            *args: Positional arguments to pass to the skill
            **kwargs: Keyword arguments to pass to the skill

        Returns:
            Result of the skill execution

        Raises:
            ValueError: If the skill is not found
        """
        skill = self.get_skill(name)
        if skill is None:
            raise ValueError(f"Skill '{name}' not found")

        self.logger.info(f"Executing skill '{name}'")
        try:
            result = skill(*args, **kwargs)
            self.logger.info(f"Skill '{name}' executed successfully")
            return result
        except Exception as e:
            self.logger.error(f"Error executing skill '{name}': {e}")
            raise

    def load_config_from_yaml(self, yaml_path: str) -> None:
        """
        Load agent configuration from a YAML file.

        Args:
            yaml_path: Path to the YAML configuration file
        """
        try:
            with open(yaml_path, 'r') as file:
                yaml_config = yaml.safe_load(file)

            # Update current config with values from YAML
            for key, value in yaml_config.items():
                if hasattr(self._config, key):
                    setattr(self._config, key, value)

            self.logger.info(f"Configuration loaded from {yaml_path}")
        except Exception as e:
            self.logger.error(f"Error loading configuration from {yaml_path}: {e}")
            raise

    def start_heartbeat(self) -> None:
        """Start the agent heartbeat task for monitoring."""
        if self._heartbeat_task is None:
            self._heartbeat_task = asyncio.create_task(self._heartbeat_loop())
            self.logger.info("Heartbeat started")

    async def _heartbeat_loop(self) -> None:
        """Internal method for the heartbeat loop."""
        while self._state in [AgentState.RUNNING, AgentState.PAUSED]:
            self.logger.debug(f"Agent heartbeat - State: {self._state.value}")
            await asyncio.sleep(self._config.heartbeat_interval)

    def start(self) -> None:
        """
        Start the agent execution.

        This method transitions the agent to the RUNNING state and begins
        execution of the main agent loop.
        """
        if self._state != AgentState.READY:
            raise RuntimeError(f"Cannot start agent from state: {self._state.value}")

        self._state = AgentState.RUNNING
        self._start_time = time.time()
        self.start_heartbeat()

        self.logger.info(f"Agent '{self._config.name}' started successfully")

    def pause(self) -> None:
        """Pause the agent execution."""
        if self._state != AgentState.RUNNING:
            raise RuntimeError(f"Cannot pause agent from state: {self._state.value}")

        self._state = AgentState.PAUSED
        self.logger.info(f"Agent '{self._config.name}' paused")

    def resume(self) -> None:
        """Resume the agent execution."""
        if self._state != AgentState.PAUSED:
            raise RuntimeError(f"Cannot resume agent from state: {self._state.value}")

        self._state = AgentState.RUNNING
        self.logger.info(f"Agent '{self._config.name}' resumed")

    def terminate(self) -> None:
        """
        Terminate the agent gracefully.

        This method initiates the termination process, transitions the agent
        to the TERMINATING state, and performs cleanup operations.
        """
        if self._state in [AgentState.TERMINATING, AgentState.TERMINATED]:
            self.logger.warning("Agent already in terminating state")
            return

        self.logger.info(f"Initiating termination for agent '{self._config.name}'")
        self._state = AgentState.TERMINATING

        # Cancel heartbeat task
        if self._heartbeat_task and not self._heartbeat_task.done():
            self._heartbeat_task.cancel()

        # Perform cleanup
        self._cleanup()

        # Set final state
        self._state = AgentState.TERMINATED
        self.logger.info(f"Agent '{self._config.name}' terminated successfully")

    def _cleanup(self) -> None:
        """Internal cleanup method for agent termination."""
        self.logger.info("Performing agent cleanup...")

        # Unregister all skills
        skill_names = list(self._skills.keys())
        for skill_name in skill_names:
            self.unregister_skill(skill_name)

        # Clear logger handlers to prevent memory leaks
        if self._logger:
            for handler in self._logger.handlers[:]:
                handler.close()
                self._logger.removeHandler(handler)

    @abstractmethod
    async def run(self) -> None:
        """
        Abstract method for the main agent execution loop.

        This method must be implemented by subclasses to define the specific
        behavior of the agent during execution.

        **Academic Focus**: This method represents the core intelligence of
        the agent and should be implemented with consideration for real-time
        performance requirements and resource constraints.
        """
        pass

    def is_running(self) -> bool:
        """Check if the agent is currently running."""
        return self._state == AgentState.RUNNING

    def execution_time(self) -> float:
        """Get the current execution time of the agent."""
        if self._start_time is not None:
            return time.time() - self._start_time
        return 0.0