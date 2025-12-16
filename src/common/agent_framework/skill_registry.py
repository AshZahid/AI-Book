"""
Skill Registry Module for Isaac Sim VSLAM Agents.

This module provides a centralized registry for managing agent skills across
the Isaac Sim VSLAM system. The registry enables dynamic skill loading,
discovery, and management for agents operating in the simulation environment.

**Academic Focus**: This implementation follows Q-Level standards with emphasis
on modularity, type safety, and clear separation between skill registration,
discovery, and execution mechanisms.
"""

import asyncio
import importlib
import inspect
from typing import Dict, List, Callable, Optional, Any, Type, get_type_hints
from pathlib import Path
from dataclasses import dataclass
from enum import Enum
import logging

from .base_agent import BaseAgent


class SkillCategory(Enum):
    """
    Enumeration for skill categories to enable organized skill management.
    """
    VSLAM = "vslam"
    MANIPULATION = "manipulation"
    NAVIGATION = "navigation"
    SENSING = "sensing"
    PLANNING = "planning"
    COMMUNICATION = "communication"
    UTILITY = "utility"


@dataclass
class SkillMetadata:
    """
    Data class containing metadata about a registered skill.
    """
    name: str
    description: str
    category: SkillCategory
    parameters: Dict[str, Any]
    return_type: Type
    required_agents: List[str]
    execution_time_estimate: float  # in seconds
    resource_requirements: Dict[str, Any]  # CPU, GPU, memory requirements
    version: str = "1.0.0"
    author: str = "Unknown"
    tags: List[str] = None

    def __post_init__(self):
        if self.tags is None:
            self.tags = []


class SkillRegistry:
    """
    Centralized registry for managing agent skills in the Isaac Sim environment.

    This class provides functionality for registering, discovering, and managing
    skills that can be used by agents operating in the Isaac Sim simulation
    environment. It supports dynamic skill loading, validation, and metadata
    management.

    **Academic Focus**: The implementation emphasizes clean architecture with
    clear separation between skill registration, validation, and execution.
    """

    def __init__(self):
        """
        Initialize the skill registry.
        """
        self._skills: Dict[str, Callable] = {}
        self._skill_metadata: Dict[str, SkillMetadata] = {}
        self._skill_categories: Dict[SkillCategory, List[str]] = {
            category: [] for category in SkillCategory
        }
        self._logger = logging.getLogger(self.__class__.__name__)

    def register_skill(
        self,
        skill_func: Callable,
        name: Optional[str] = None,
        description: str = "",
        category: SkillCategory = SkillCategory.UTILITY,
        parameters: Optional[Dict[str, Any]] = None,
        return_type: Optional[Type] = None,
        required_agents: Optional[List[str]] = None,
        execution_time_estimate: float = 1.0,
        resource_requirements: Optional[Dict[str, Any]] = None,
        version: str = "1.0.0",
        author: str = "Unknown",
        tags: Optional[List[str]] = None
    ) -> str:
        """
        Register a skill in the registry.

        Args:
            skill_func: The skill function to register
            name: Name for the skill (if None, uses function name)
            description: Description of what the skill does
            category: Category of the skill for organization
            parameters: Dictionary of expected parameters with type hints
            return_type: Expected return type of the skill
            required_agents: List of required agent types for this skill
            execution_time_estimate: Estimated execution time in seconds
            resource_requirements: Dictionary of resource requirements
            version: Version of the skill
            author: Author of the skill
            tags: List of tags for skill discovery

        Returns:
            The registered skill name
        """
        skill_name = name or skill_func.__name__

        # Validate skill function
        if not callable(skill_func):
            raise ValueError(f"Skill {skill_name} is not callable")

        # Get type hints if not provided
        if parameters is None:
            sig = inspect.signature(skill_func)
            type_hints = get_type_hints(skill_func)
            parameters = {}
            for param_name, param in sig.parameters.items():
                param_type = type_hints.get(param_name, Any)
                parameters[param_name] = {
                    'type': param_type,
                    'default': param.default if param.default != inspect.Parameter.empty else None,
                    'required': param.default == inspect.Parameter.empty
                }

        if return_type is None:
            type_hints = get_type_hints(skill_func)
            return_type = type_hints.get('return', Any)

        # Create metadata
        metadata = SkillMetadata(
            name=skill_name,
            description=description,
            category=category,
            parameters=parameters,
            return_type=return_type,
            required_agents=required_agents or [],
            execution_time_estimate=execution_time_estimate,
            resource_requirements=resource_requirements or {},
            version=version,
            author=author,
            tags=tags or []
        )

        # Register skill and metadata
        self._skills[skill_name] = skill_func
        self._skill_metadata[skill_name] = metadata
        self._skill_categories[category].append(skill_name)

        self._logger.info(f"Skill '{skill_name}' registered in category '{category.value}'")

        return skill_name

    def unregister_skill(self, name: str) -> bool:
        """
        Unregister a skill from the registry.

        Args:
            name: Name of the skill to unregister

        Returns:
            True if skill was successfully unregistered, False otherwise
        """
        if name not in self._skills:
            self._logger.warning(f"Skill '{name}' not found for unregistration")
            return False

        # Get the skill's category
        metadata = self._skill_metadata[name]
        if name in self._skill_categories[metadata.category]:
            self._skill_categories[metadata.category].remove(name)

        # Remove skill and metadata
        del self._skills[name]
        del self._skill_metadata[name]

        self._logger.info(f"Skill '{name}' unregistered")

        return True

    def get_skill(self, name: str) -> Optional[Callable]:
        """
        Get a skill by name.

        Args:
            name: Name of the skill to retrieve

        Returns:
            The skill function if found, None otherwise
        """
        return self._skills.get(name)

    def get_skill_metadata(self, name: str) -> Optional[SkillMetadata]:
        """
        Get metadata for a skill by name.

        Args:
            name: Name of the skill

        Returns:
            Skill metadata if found, None otherwise
        """
        return self._skill_metadata.get(name)

    def list_skills(self) -> List[str]:
        """
        Get a list of all registered skill names.

        Returns:
            List of all skill names
        """
        return list(self._skills.keys())

    def list_skills_by_category(self, category: SkillCategory) -> List[str]:
        """
        Get a list of skills in a specific category.

        Args:
            category: Category to filter skills by

        Returns:
            List of skill names in the specified category
        """
        return self._skill_categories.get(category, [])

    def find_skills_by_tag(self, tag: str) -> List[str]:
        """
        Find skills by a specific tag.

        Args:
            tag: Tag to search for

        Returns:
            List of skill names that have the specified tag
        """
        matching_skills = []
        for name, metadata in self._skill_metadata.items():
            if tag in metadata.tags:
                matching_skills.append(name)
        return matching_skills

    def find_skills_by_author(self, author: str) -> List[str]:
        """
        Find skills by author.

        Args:
            author: Author name to search for

        Returns:
            List of skill names by the specified author
        """
        matching_skills = []
        for name, metadata in self._skill_metadata.items():
            if metadata.author.lower() == author.lower():
                matching_skills.append(name)
        return matching_skills

    def execute_skill(self, name: str, *args, **kwargs) -> Any:
        """
        Execute a registered skill.

        Args:
            name: Name of the skill to execute
            *args: Positional arguments to pass to the skill
            **kwargs: Keyword arguments to pass to the skill

        Returns:
            Result of the skill execution

        Raises:
            KeyError: If the skill is not found
            Exception: If the skill execution fails
        """
        skill = self.get_skill(name)
        if skill is None:
            raise KeyError(f"Skill '{name}' not found in registry")

        self._logger.info(f"Executing skill '{name}'")
        try:
            result = skill(*args, **kwargs)
            self._logger.info(f"Skill '{name}' executed successfully")
            return result
        except Exception as e:
            self._logger.error(f"Error executing skill '{name}': {e}")
            raise

    async def execute_skill_async(self, name: str, *args, **kwargs) -> Any:
        """
        Execute a registered skill asynchronously.

        Args:
            name: Name of the skill to execute
            *args: Positional arguments to pass to the skill
            **kwargs: Keyword arguments to pass to the skill

        Returns:
            Result of the skill execution
        """
        skill = self.get_skill(name)
        if skill is None:
            raise KeyError(f"Skill '{name}' not found in registry")

        self._logger.info(f"Executing skill '{name}' asynchronously")
        try:
            # If the skill is already async, await it directly
            if asyncio.iscoroutinefunction(skill):
                result = await skill(*args, **kwargs)
            else:
                # If it's synchronous, run in executor
                loop = asyncio.get_event_loop()
                result = await loop.run_in_executor(None, lambda: skill(*args, **kwargs))

            self._logger.info(f"Skill '{name}' executed successfully (async)")
            return result
        except Exception as e:
            self._logger.error(f"Error executing skill '{name}' (async): {e}")
            raise

    def validate_skill_compatibility(self, name: str, agent: BaseAgent) -> bool:
        """
        Validate if a skill is compatible with a specific agent.

        Args:
            name: Name of the skill to validate
            agent: Agent to validate compatibility with

        Returns:
            True if compatible, False otherwise
        """
        metadata = self.get_skill_metadata(name)
        if metadata is None:
            return False

        # Check if agent type is in required agents list
        # This is a simplified check - in a real implementation, this would be more complex
        if metadata.required_agents:
            agent_type = type(agent).__name__
            if agent_type not in metadata.required_agents:
                self._logger.warning(f"Agent type '{agent_type}' not in required agents for skill '{name}'")
                return False

        return True

    def get_resource_requirements(self, name: str) -> Optional[Dict[str, Any]]:
        """
        Get resource requirements for a specific skill.

        Args:
            name: Name of the skill

        Returns:
            Resource requirements dictionary if found, None otherwise
        """
        metadata = self.get_skill_metadata(name)
        if metadata:
            return metadata.resource_requirements
        return None

    def load_skills_from_module(self, module_path: str) -> List[str]:
        """
        Load and register skills from a Python module.

        Args:
            module_path: Path to the Python module containing skills

        Returns:
            List of skill names that were successfully loaded
        """
        loaded_skills = []

        try:
            # Import the module
            spec = importlib.util.spec_from_file_location("skills_module", module_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # Look for functions with skill registration decorators or patterns
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if callable(attr) and not attr_name.startswith('_'):
                    # Simple heuristic: if it has certain attributes or follows naming convention
                    # In a real implementation, we'd look for @skill decorators
                    try:
                        # Register with basic metadata
                        skill_name = self.register_skill(
                            attr,
                            name=attr_name,
                            description=f"Auto-registered skill from {module_path}"
                        )
                        loaded_skills.append(skill_name)
                        self._logger.info(f"Auto-registered skill '{attr_name}' from module")
                    except Exception as e:
                        self._logger.warning(f"Could not register '{attr_name}': {e}")

        except Exception as e:
            self._logger.error(f"Error loading skills from module {module_path}: {e}")

        return loaded_skills

    def get_category_statistics(self) -> Dict[str, int]:
        """
        Get statistics about skills by category.

        Returns:
            Dictionary with category names and their skill counts
        """
        stats = {}
        for category, skills in self._skill_categories.items():
            stats[category.value] = len(skills)
        return stats

    def search_skills(self, query: str) -> List[str]:
        """
        Search for skills by name, description, or tags.

        Args:
            query: Search query string

        Returns:
            List of skill names matching the query
        """
        query_lower = query.lower()
        matching_skills = []

        for name, metadata in self._skill_metadata.items():
            # Search in name, description, and tags
            if (query_lower in name.lower() or
                query_lower in metadata.description.lower() or
                any(query_lower in tag.lower() for tag in metadata.tags)):
                matching_skills.append(name)

        return matching_skills