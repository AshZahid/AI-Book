"""
Configuration Management System for Isaac Sim VSLAM Agents.

This module provides a comprehensive configuration management system using YAML
files for the Isaac Sim VSLAM agents. The system supports hierarchical
configuration, validation, and dynamic reloading of configuration parameters.

**Academic Focus**: This implementation follows Q-Level standards with emphasis
on type safety, validation, and clear separation between configuration loading,
validation, and access patterns.
"""

import os
import yaml
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union, TypeVar, Generic
from dataclasses import dataclass, asdict
from enum import Enum
import logging
from copy import deepcopy


class ConfigScope(Enum):
    """
    Enumeration for configuration scopes to enable hierarchical configuration management.
    """
    GLOBAL = "global"
    AGENT = "agent"
    ENVIRONMENT = "environment"
    SESSION = "session"
    RUNTIME = "runtime"


@dataclass
class ConfigValidationRule:
    """
    Data class for configuration validation rules.
    """
    field_name: str
    required: bool = True
    field_type: Optional[type] = None
    min_value: Optional[Union[int, float]] = None
    max_value: Optional[Union[int, float]] = None
    allowed_values: Optional[List[Any]] = None
    regex_pattern: Optional[str] = None
    description: str = ""


class ConfigurationError(Exception):
    """
    Custom exception for configuration-related errors.
    """
    pass


class ConfigManager:
    """
    Centralized configuration manager for Isaac Sim VSLAM agents.

    This class provides functionality for loading, validating, and managing
    configuration parameters from YAML files. It supports hierarchical
    configuration with multiple scopes and provides validation mechanisms
    to ensure configuration integrity.

    **Academic Focus**: The implementation emphasizes clean architecture with
    clear separation between configuration loading, validation, and access.
    """

    def __init__(self, config_dir: Optional[str] = None):
        """
        Initialize the configuration manager.

        Args:
            config_dir: Optional directory containing configuration files
        """
        self._config_dir = Path(config_dir) if config_dir else Path.cwd() / "config"
        self._config_cache: Dict[str, Dict[str, Any]] = {}
        self._validation_rules: Dict[str, List[ConfigValidationRule]] = {}
        self._logger = logging.getLogger(self.__class__.__name__)
        self._config_scopes: Dict[ConfigScope, Dict[str, Any]] = {
            scope: {} for scope in ConfigScope
        }

    def load_config(self, config_name: str, scope: ConfigScope = ConfigScope.AGENT) -> Dict[str, Any]:
        """
        Load a configuration from a YAML file.

        Args:
            config_name: Name of the configuration file (without extension)
            scope: Scope of the configuration

        Returns:
            Loaded configuration dictionary
        """
        # Check cache first
        cache_key = f"{scope.value}_{config_name}"
        if cache_key in self._config_cache:
            self._logger.debug(f"Loading config '{config_name}' from cache")
            return deepcopy(self._config_cache[cache_key])

        # Construct file path
        config_path = self._config_dir / f"{config_name}.yaml"

        if not config_path.exists():
            config_path = self._config_dir / f"{config_name}.yml"

        if not config_path.exists():
            raise ConfigurationError(f"Configuration file not found: {config_path}")

        try:
            with open(config_path, 'r') as file:
                config_data = yaml.safe_load(file)

            if config_data is None:
                config_data = {}

            # Validate configuration if rules exist
            self._validate_config(config_data, config_name)

            # Store in cache
            self._config_cache[cache_key] = deepcopy(config_data)

            # Store in scope
            self._config_scopes[scope] = {**self._config_scopes[scope], **config_data}

            self._logger.info(f"Configuration '{config_name}' loaded successfully from {config_path}")

            return deepcopy(config_data)

        except yaml.YAMLError as e:
            raise ConfigurationError(f"Error parsing YAML in {config_path}: {e}")
        except Exception as e:
            raise ConfigurationError(f"Error loading configuration {config_path}: {e}")

    def load_multiple_configs(self, config_names: List[str], scope: ConfigScope = ConfigScope.AGENT) -> Dict[str, Any]:
        """
        Load multiple configurations and merge them.

        Args:
            config_names: List of configuration names to load
            scope: Scope of the configuration

        Returns:
            Merged configuration dictionary
        """
        merged_config = {}

        for config_name in config_names:
            config = self.load_config(config_name, scope)
            merged_config = self._deep_merge(merged_config, config)

        return merged_config

    def get_config_value(self, key: str, default: Any = None, scope: ConfigScope = ConfigScope.AGENT) -> Any:
        """
        Get a specific configuration value using dot notation.

        Args:
            key: Configuration key using dot notation (e.g., 'agent.name')
            default: Default value if key is not found
            scope: Scope to search in

        Returns:
            Configuration value or default
        """
        config = self._config_scopes[scope]
        keys = key.split('.')

        current = config
        for k in keys:
            if isinstance(current, dict) and k in current:
                current = current[k]
            else:
                return default

        return current

    def set_config_value(self, key: str, value: Any, scope: ConfigScope = ConfigScope.RUNTIME) -> None:
        """
        Set a specific configuration value using dot notation.

        Args:
            key: Configuration key using dot notation (e.g., 'agent.name')
            value: Value to set
            scope: Scope to set the value in
        """
        config = self._config_scopes[scope]
        keys = key.split('.')

        current = config
        for k in keys[:-1]:
            if k not in current or not isinstance(current[k], dict):
                current[k] = {}
            current = current[k]

        current[keys[-1]] = value

    def add_validation_rules(self, config_name: str, rules: List[ConfigValidationRule]) -> None:
        """
        Add validation rules for a specific configuration.

        Args:
            config_name: Name of the configuration
            rules: List of validation rules
        """
        self._validation_rules[config_name] = rules
        self._logger.info(f"Added {len(rules)} validation rules for config '{config_name}'")

    def _validate_config(self, config_data: Dict[str, Any], config_name: str) -> None:
        """
        Validate configuration data against registered rules.

        Args:
            config_data: Configuration data to validate
            config_name: Name of the configuration being validated
        """
        if config_name not in self._validation_rules:
            return

        rules = self._validation_rules[config_name]
        errors = []

        for rule in rules:
            value = self._get_nested_value(config_data, rule.field_name)

            # Check if required field exists
            if rule.required and value is None:
                errors.append(f"Required field '{rule.field_name}' is missing")
                continue

            if value is not None:
                # Check type
                if rule.field_type and not isinstance(value, rule.field_type):
                    errors.append(f"Field '{rule.field_name}' has wrong type. Expected {rule.field_type}, got {type(value)}")

                # Check min/max values
                if rule.field_type in (int, float):
                    if rule.min_value is not None and value < rule.min_value:
                        errors.append(f"Field '{rule.field_name}' is below minimum value {rule.min_value}")
                    if rule.max_value is not None and value > rule.max_value:
                        errors.append(f"Field '{rule.field_name}' exceeds maximum value {rule.max_value}")

                # Check allowed values
                if rule.allowed_values and value not in rule.allowed_values:
                    errors.append(f"Field '{rule.field_name}' has invalid value '{value}'. Allowed: {rule.allowed_values}")

        if errors:
            error_msg = f"Configuration validation failed for '{config_name}': " + "; ".join(errors)
            raise ConfigurationError(error_msg)

    def _get_nested_value(self, data: Dict[str, Any], key_path: str) -> Any:
        """
        Get a nested value using dot notation.

        Args:
            data: Dictionary to search in
            key_path: Key path using dot notation

        Returns:
            Value at the specified path or None if not found
        """
        keys = key_path.split('.')
        current = data

        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return None

        return current

    def _deep_merge(self, base: Dict[str, Any], update: Dict[str, Any]) -> Dict[str, Any]:
        """
        Deep merge two dictionaries.

        Args:
            base: Base dictionary
            update: Dictionary to merge into base

        Returns:
            Merged dictionary
        """
        result = deepcopy(base)

        for key, value in update.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._deep_merge(result[key], value)
            else:
                result[key] = deepcopy(value)

        return result

    def save_config(self, config_data: Dict[str, Any], config_name: str, scope: ConfigScope = ConfigScope.AGENT) -> None:
        """
        Save configuration data to a YAML file.

        Args:
            config_data: Configuration data to save
            config_name: Name of the configuration file (without extension)
            scope: Scope of the configuration
        """
        config_path = self._config_dir / f"{config_name}.yaml"

        # Create config directory if it doesn't exist
        self._config_dir.mkdir(parents=True, exist_ok=True)

        try:
            with open(config_path, 'w') as file:
                yaml.dump(config_data, file, default_flow_style=False, indent=2)

            # Update cache and scope
            cache_key = f"{scope.value}_{config_name}"
            self._config_cache[cache_key] = deepcopy(config_data)
            self._config_scopes[scope] = {**self._config_scopes[scope], **config_data}

            self._logger.info(f"Configuration '{config_name}' saved to {config_path}")

        except Exception as e:
            raise ConfigurationError(f"Error saving configuration to {config_path}: {e}")

    def get_available_configs(self) -> List[str]:
        """
        Get a list of available configuration files.

        Returns:
            List of configuration file names (without extension)
        """
        configs = []

        for ext in ['.yaml', '.yml']:
            pattern = f"*{ext}"
            for config_file in self._config_dir.glob(pattern):
                config_name = config_file.stem
                if config_name not in configs:
                    configs.append(config_name)

        return configs

    def clear_cache(self) -> None:
        """
        Clear the configuration cache.
        """
        self._config_cache.clear()
        self._logger.info("Configuration cache cleared")

    def reload_config(self, config_name: str, scope: ConfigScope = ConfigScope.AGENT) -> Dict[str, Any]:
        """
        Reload a configuration from file, bypassing cache.

        Args:
            config_name: Name of the configuration to reload
            scope: Scope of the configuration

        Returns:
            Reloaded configuration dictionary
        """
        # Remove from cache to force reload
        cache_key = f"{scope.value}_{config_name}"
        if cache_key in self._config_cache:
            del self._config_cache[cache_key]

        return self.load_config(config_name, scope)

    def get_config_schema(self, config_name: str) -> Dict[str, Any]:
        """
        Generate a schema for a configuration based on validation rules.

        Args:
            config_name: Name of the configuration

        Returns:
            Schema dictionary describing the configuration structure
        """
        schema = {
            "config_name": config_name,
            "properties": {},
            "required": []
        }

        if config_name in self._validation_rules:
            for rule in self._validation_rules[config_name]:
                prop_info = {
                    "type": rule.field_type.__name__ if rule.field_type else "any",
                    "description": rule.description
                }

                if rule.min_value is not None:
                    prop_info["minimum"] = rule.min_value
                if rule.max_value is not None:
                    prop_info["maximum"] = rule.max_value
                if rule.allowed_values:
                    prop_info["enum"] = rule.allowed_values

                schema["properties"][rule.field_name] = prop_info

                if rule.required:
                    schema["required"].append(rule.field_name)

        return schema

    def validate_config_data(self, config_data: Dict[str, Any], schema: Dict[str, Any]) -> List[str]:
        """
        Validate configuration data against a schema.

        Args:
            config_data: Configuration data to validate
            schema: Schema to validate against

        Returns:
            List of validation errors
        """
        errors = []

        # Check required fields
        for required_field in schema.get("required", []):
            if required_field not in config_data:
                errors.append(f"Required field '{required_field}' is missing")

        # Validate properties
        for field_name, field_schema in schema.get("properties", {}).items():
            if field_name in config_data:
                value = config_data[field_name]
                field_type_name = field_schema.get("type")

                # Type validation
                if field_type_name and field_type_name != "any":
                    expected_type = getattr(__builtins__, field_type_name, None)
                    if expected_type and not isinstance(value, expected_type):
                        errors.append(f"Field '{field_name}' has wrong type. Expected {field_type_name}, got {type(value).__name__}")

                # Range validation
                if "minimum" in field_schema and value < field_schema["minimum"]:
                    errors.append(f"Field '{field_name}' is below minimum value {field_schema['minimum']}")
                if "maximum" in field_schema and value > field_schema["maximum"]:
                    errors.append(f"Field '{field_name}' exceeds maximum value {field_schema['maximum']}")

                # Enum validation
                if "enum" in field_schema and value not in field_schema["enum"]:
                    errors.append(f"Field '{field_name}' has invalid value '{value}'. Allowed: {field_schema['enum']}")

        return errors


# Global configuration manager instance
_config_manager: Optional[ConfigManager] = None


def get_config_manager(config_dir: Optional[str] = None) -> ConfigManager:
    """
    Get the global configuration manager instance.

    Args:
        config_dir: Optional directory containing configuration files

    Returns:
        Configuration manager instance
    """
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager(config_dir)
    return _config_manager