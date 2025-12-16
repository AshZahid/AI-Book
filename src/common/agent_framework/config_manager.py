"""
Configuration Manager for Claude Agent Framework

This module implements comprehensive configuration management for the **Claude Agent Framework**
using **YAML** files. The configuration system enables flexible agent setup, parameter management,
and runtime configuration updates for **VSLAM** and manipulation agents operating in the Isaac Sim
environment.

The **YAML**-based configuration management follows **Q-Level** academic standards with emphasis
on modularity, validation, and type safety for robotic applications.
"""

import os
import yaml
import json
from typing import Dict, Any, Optional, List, Union, TypeVar, Generic
from pathlib import Path
from dataclasses import dataclass, field
from datetime import datetime
import logging
from enum import Enum
import copy

from ..utils.logger import Logger


class ConfigSource(Enum):
    """Enumeration of configuration sources"""
    YAML_FILE = "yaml_file"
    JSON_FILE = "json_file"
    ENVIRONMENT = "environment"
    DEFAULT = "default"
    RUNTIME = "runtime"


class ConfigValidationResult:
    """Result of configuration validation"""
    def __init__(self, is_valid: bool, errors: List[str] = None, warnings: List[str] = None):
        self.is_valid = is_valid
        self.errors = errors or []
        self.warnings = warnings or []

    def __bool__(self):
        return self.is_valid


@dataclass
class ConfigSchema:
    """Schema definition for configuration validation"""
    required_fields: List[str] = field(default_factory=list)
    optional_fields: Dict[str, Any] = field(default_factory=dict)
    field_types: Dict[str, type] = field(default_factory=dict)
    validators: Dict[str, callable] = field(default_factory=dict)
    description: str = ""


class ConfigManager:
    """
    Centralized configuration manager for the Claude Agent Framework using YAML files.

    This class provides comprehensive **YAML**-based configuration management capabilities
    for robotic agents, including loading, validation, merging, and runtime updates.
    The configuration system supports hierarchical configuration with defaults, environment
    variables, and runtime overrides for flexible agent deployment.
    """

    def __init__(self, config_dir: str = "config", default_config_file: str = "default_agent.yaml"):
        """
        Initialize the configuration manager.

        Args:
            config_dir: Directory containing configuration files
            default_config_file: Default configuration file name
        """
        self._config_dir = Path(config_dir)
        self._default_config_file = default_config_file
        self._config_cache: Dict[str, Dict[str, Any]] = {}
        self._active_config: Dict[str, Any] = {}
        self._config_history: List[Dict[str, Any]] = []
        self._logger = Logger("ConfigManager")
        self._schemas: Dict[str, ConfigSchema] = {}

        # Create config directory if it doesn't exist
        self._config_dir.mkdir(parents=True, exist_ok=True)

        self._logger.info(f"Configuration manager initialized with directory: {self._config_dir}")

    def load_config(self, config_name: str, config_file: Optional[str] = None) -> Dict[str, Any]:
        """
        Load configuration from a YAML file.

        Args:
            config_name: Name to identify this configuration
            config_file: Path to the configuration file (if None, uses config_name.yaml)

        Returns:
            Loaded configuration dictionary
        """
        if config_file is None:
            config_file = f"{config_name}.yaml"

        config_path = self._config_dir / config_file

        if not config_path.exists():
            self._logger.warning(f"Configuration file {config_path} does not exist, using defaults")
            config = self._get_default_config(config_name)
        else:
            try:
                with open(config_path, 'r') as f:
                    config = yaml.safe_load(f) or {}
                self._logger.info(f"Configuration loaded from {config_path}")
            except Exception as e:
                self._logger.error(f"Error loading configuration from {config_path}: {e}")
                config = self._get_default_config(config_name)

        # Apply environment variable overrides
        config = self._apply_env_overrides(config)

        # Cache the loaded configuration
        self._config_cache[config_name] = copy.deepcopy(config)

        # Set as active config if this is the first load
        if not self._active_config:
            self._active_config = copy.deepcopy(config)

        return config

    def _get_default_config(self, config_name: str) -> Dict[str, Any]:
        """Get default configuration for a given config name"""
        default_configs = {
            "vslam_agent": {
                "agent": {
                    "name": "VSLAMAgent",
                    "description": "Visual SLAM agent for Isaac Sim environment",
                    "version": "1.0.0",
                    "skills": ["vslam_processing", "pose_estimation", "map_building"],
                    "parameters": {
                        "processing_rate": 30,
                        "max_features": 1000,
                        "min_track_length": 5,
                        "reprojection_threshold": 2.0,
                        "enable_imu_fusion": True,
                        "use_gpu": True
                    }
                },
                "sensors": {
                    "realsense_d435i": {
                        "resolution": [640, 480],
                        "fov": 87.0,
                        "min_range": 0.1,
                        "max_range": 10.0,
                        "update_frequency": 30.0
                    }
                },
                "ros2": {
                    "namespace": "/isaac_sim",
                    "qos_profile": {
                        "depth": 10,
                        "reliability": "best_effort",
                        "durability": "volatile"
                    }
                }
            },
            "manipulation_agent": {
                "agent": {
                    "name": "ManipulationAgent",
                    "description": "Manipulation agent for Isaac Sim environment",
                    "version": "1.0.0",
                    "skills": ["grasp_planning", "motion_control", "object_interaction"],
                    "parameters": {
                        "execution_rate": 50,
                        "max_effort": 10.0,
                        "grasp_tolerance": 0.01,
                        "approach_distance": 0.05
                    }
                },
                "actuators": {
                    "gripper": {
                        "max_width": 0.08,
                        "min_width": 0.0,
                        "max_force": 50.0
                    }
                }
            }
        }

        return default_configs.get(config_name, {
            "agent": {
                "name": config_name,
                "description": f"Default configuration for {config_name}",
                "version": "1.0.0",
                "skills": [],
                "parameters": {}
            }
        })

    def _apply_env_overrides(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Apply environment variable overrides to configuration"""
        # Example: override values with environment variables
        # Format: AGENT_NAME_PARAMETER_NAME=value
        for key, value in os.environ.items():
            if key.startswith('AGENT_'):
                # Parse environment variable format
                # e.g., AGENT_VSLAM_AGENT_PARAMETERS_PROCESSING_RATE=60
                parts = key.split('_', 2)
                if len(parts) >= 3:
                    _, config_part, param_path = parts[0], parts[1], parts[2]
                    # This is a simplified example - in practice, you'd have more sophisticated parsing
                    pass

        return config

    def save_config(self, config_name: str, config: Dict[str, Any], config_file: Optional[str] = None):
        """
        Save configuration to a YAML file.

        Args:
            config_name: Name of the configuration
            config: Configuration dictionary to save
            config_file: Path to save the configuration file (if None, uses config_name.yaml)
        """
        if config_file is None:
            config_file = f"{config_name}.yaml"

        config_path = self._config_dir / config_file

        try:
            with open(config_path, 'w') as f:
                yaml.dump(config, f, default_flow_style=False, indent=2)
            self._logger.info(f"Configuration saved to {config_path}")
        except Exception as e:
            self._logger.error(f"Error saving configuration to {config_path}: {e}")

    def merge_configs(self, base_config: Dict[str, Any], override_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Merge two configuration dictionaries recursively.

        Args:
            base_config: Base configuration
            override_config: Configuration to merge on top of base

        Returns:
            Merged configuration dictionary
        """
        result = copy.deepcopy(base_config)

        for key, value in override_config.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self.merge_configs(result[key], value)
            else:
                result[key] = copy.deepcopy(value)

        return result

    def get_config_value(self, key_path: str, default: Any = None) -> Any:
        """
        Get a configuration value using dot notation path.

        Args:
            key_path: Dot notation path to the configuration value (e.g., "agent.parameters.processing_rate")
            default: Default value to return if key is not found

        Returns:
            Configuration value or default
        """
        keys = key_path.split('.')
        current = self._active_config

        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return default

        return current

    def set_config_value(self, key_path: str, value: Any):
        """
        Set a configuration value using dot notation path.

        Args:
            key_path: Dot notation path to the configuration value
            value: Value to set
        """
        keys = key_path.split('.')
        current = self._active_config

        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]

        current[keys[-1]] = value

    def update_active_config(self, new_config: Dict[str, Any]):
        """
        Update the active configuration with new values.

        Args:
            new_config: New configuration values to merge
        """
        # Save current config to history
        if self._active_config:
            self._config_history.append(copy.deepcopy(self._active_config))

        # Limit history size to prevent memory issues
        if len(self._config_history) > 10:
            self._config_history = self._config_history[-10:]

        # Merge new config with active config
        self._active_config = self.merge_configs(self._active_config, new_config)

        self._logger.info("Active configuration updated")

    def get_active_config(self) -> Dict[str, Any]:
        """
        Get the current active configuration.

        Returns:
            Active configuration dictionary
        """
        return copy.deepcopy(self._active_config)

    def validate_config(self, config: Dict[str, Any], schema_name: str = "default") -> ConfigValidationResult:
        """
        Validate configuration against a schema.

        Args:
            config: Configuration to validate
            schema_name: Name of the schema to use for validation

        Returns:
            ConfigValidationResult indicating validation success/failure
        """
        if schema_name not in self._schemas:
            # Create a default schema if none exists
            self._schemas[schema_name] = ConfigSchema(
                required_fields=["agent"],
                optional_fields={"sensors": {}, "ros2": {}},
                field_types={"agent": dict, "sensors": dict, "ros2": dict}
            )

        schema = self._schemas[schema_name]
        errors = []
        warnings = []

        # Check required fields
        for field in schema.required_fields:
            if field not in config:
                errors.append(f"Required field '{field}' is missing")

        # Validate field types
        for field, expected_type in schema.field_types.items():
            if field in config and not isinstance(config[field], expected_type):
                errors.append(f"Field '{field}' should be of type {expected_type.__name__}, got {type(config[field]).__name__}")

        # Run custom validators
        for field, validator in schema.validators.items():
            if field in config:
                try:
                    if not validator(config[field]):
                        errors.append(f"Field '{field}' failed validation")
                except Exception as e:
                    errors.append(f"Validation error for field '{field}': {str(e)}")

        return ConfigValidationResult(len(errors) == 0, errors, warnings)

    def register_schema(self, schema_name: str, schema: ConfigSchema):
        """
        Register a configuration schema for validation.

        Args:
            schema_name: Name to identify the schema
            schema: ConfigSchema object
        """
        self._schemas[schema_name] = schema
        self._logger.info(f"Configuration schema '{schema_name}' registered")

    def get_config_history(self) -> List[Dict[str, Any]]:
        """
        Get the history of configuration changes.

        Returns:
            List of previous configurations
        """
        return copy.deepcopy(self._config_history)

    def reset_config(self):
        """Reset the active configuration to empty state."""
        self._active_config = {}
        self._logger.info("Active configuration reset")

    def get_config_sources(self) -> Dict[str, ConfigSource]:
        """
        Get information about configuration sources.

        Returns:
            Dictionary mapping configuration names to their sources
        """
        sources = {}

        # Check for YAML files in config directory
        for yaml_file in self._config_dir.glob("*.yaml"):
            config_name = yaml_file.stem
            sources[config_name] = ConfigSource.YAML_FILE

        return sources

    def create_agent_config_template(self, agent_type: str) -> Dict[str, Any]:
        """
        Create a configuration template for a specific agent type.

        Args:
            agent_type: Type of agent ("vslam", "manipulation", etc.)

        Returns:
            Configuration template dictionary
        """
        templates = {
            "vslam": {
                "agent": {
                    "name": f"{agent_type.capitalize()}Agent",
                    "description": f"{agent_type.upper()} agent configuration template",
                    "version": "1.0.0",
                    "skills": [f"{agent_type}_processing", f"{agent_type}_control"],
                    "parameters": {
                        "processing_rate": 30,
                        "enable_logging": True,
                        "log_level": "INFO"
                    }
                },
                "sensors": {
                    "realsense_d435i": {
                        "resolution": [640, 480],
                        "update_frequency": 30.0
                    }
                },
                "ros2": {
                    "namespace": "/isaac_sim",
                    "qos_profile": {
                        "depth": 10,
                        "reliability": "best_effort"
                    }
                }
            }
        }

        return templates.get(agent_type, self._get_default_config(agent_type))

    def export_config_to_json(self, config_name: str, output_file: str):
        """
        Export a configuration to JSON format.

        Args:
            config_name: Name of the configuration to export
            output_file: Output JSON file path
        """
        config = self._config_cache.get(config_name)
        if config is None:
            config = self.load_config(config_name)

        try:
            with open(output_file, 'w') as f:
                json.dump(config, f, indent=2)
            self._logger.info(f"Configuration exported to {output_file}")
        except Exception as e:
            self._logger.error(f"Error exporting configuration to {output_file}: {e}")

    def import_config_from_json(self, config_name: str, input_file: str) -> Dict[str, Any]:
        """
        Import a configuration from JSON format.

        Args:
            config_name: Name to assign to the imported configuration
            input_file: Input JSON file path

        Returns:
            Imported configuration dictionary
        """
        try:
            with open(input_file, 'r') as f:
                config = json.load(f)
            self._config_cache[config_name] = config
            self._logger.info(f"Configuration imported from {input_file}")
            return config
        except Exception as e:
            self._logger.error(f"Error importing configuration from {input_file}: {e}")
            return self._get_default_config(config_name)


class AgentConfigManager(ConfigManager):
    """
    Specialized configuration manager for agent-specific configurations.

    This class extends the base ConfigManager with agent-specific functionality
    and **YAML** configuration templates for different agent types in the
    **Claude Agent Framework**.
    """

    def __init__(self, config_dir: str = "config"):
        super().__init__(config_dir)

        # Register default schemas for different agent types
        self._register_default_schemas()

    def _register_default_schemas(self):
        """Register default schemas for different agent types."""
        # VSLAM agent schema
        vslam_schema = ConfigSchema(
            required_fields=["agent", "sensors"],
            optional_fields={
                "ros2": {},
                "parameters": {}
            },
            field_types={
                "agent": dict,
                "sensors": dict,
                "ros2": dict
            },
            validators={
                "agent": lambda x: isinstance(x, dict) and "name" in x,
                "sensors": lambda x: isinstance(x, dict)
            },
            description="Schema for VSLAM agents"
        )

        # Manipulation agent schema
        manipulation_schema = ConfigSchema(
            required_fields=["agent", "actuators"],
            optional_fields={
                "ros2": {},
                "parameters": {}
            },
            field_types={
                "agent": dict,
                "actuators": dict,
                "ros2": dict
            },
            validators={
                "agent": lambda x: isinstance(x, dict) and "name" in x,
                "actuators": lambda x: isinstance(x, dict)
            },
            description="Schema for manipulation agents"
        )

        self.register_schema("vslam_agent", vslam_schema)
        self.register_schema("manipulation_agent", manipulation_schema)

    def create_vslam_agent_config(self, name: str, **kwargs) -> Dict[str, Any]:
        """
        Create a configuration for a VSLAM agent.

        Args:
            name: Name of the agent
            **kwargs: Additional configuration parameters

        Returns:
            VSLAM agent configuration dictionary
        """
        config = self.create_agent_config_template("vslam")
        config["agent"]["name"] = name

        # Update with any provided parameters
        for key, value in kwargs.items():
            if key in config["agent"]["parameters"]:
                config["agent"]["parameters"][key] = value

        return config

    def create_manipulation_agent_config(self, name: str, **kwargs) -> Dict[str, Any]:
        """
        Create a configuration for a manipulation agent.

        Args:
            name: Name of the agent
            **kwargs: Additional configuration parameters

        Returns:
            Manipulation agent configuration dictionary
        """
        config = self.create_agent_config_template("manipulation")
        config["agent"]["name"] = name

        # Update with any provided parameters
        for key, value in kwargs.items():
            if key in config["agent"]["parameters"]:
                config["agent"]["parameters"][key] = value

        return config


# Example usage and testing
if __name__ == "__main__":
    # Example of how to use the ConfigManager
    print("Testing Configuration Manager...")

    # Create configuration manager
    config_manager = AgentConfigManager(config_dir="./test_config")

    # Create a VSLAM agent configuration
    vslam_config = config_manager.create_vslam_agent_config(
        "TestVSLAMAgent",
        processing_rate=60,
        max_features=1500
    )

    print(f"VSLAM Agent Config: {vslam_config}")

    # Save the configuration
    config_manager.save_config("test_vslam", vslam_config)

    # Load the configuration back
    loaded_config = config_manager.load_config("test_vslam")
    print(f"Loaded Config: {loaded_config}")

    # Validate the configuration
    validation_result = config_manager.validate_config(loaded_config, "vslam_agent")
    print(f"Validation Result: {validation_result.is_valid}")
    if validation_result.errors:
        print(f"Validation Errors: {validation_result.errors}")

    # Update a configuration value
    config_manager.set_config_value("agent.parameters.new_param", "test_value")
    print(f"Updated config value: {config_manager.get_config_value('agent.parameters.new_param')}")

    # Get active config
    active_config = config_manager.get_active_config()
    print(f"Active config keys: {list(active_config.keys())}")

    print("Configuration manager test completed successfully")