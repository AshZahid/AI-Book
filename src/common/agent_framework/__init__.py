"""
Common Agent Framework for Isaac Sim VSLAM Agents.

This module provides the foundational classes and utilities for creating AI agents
that operate within the Isaac Sim environment for VSLAM and manipulation tasks.
"""

from .base_agent import BaseAgent
from .skill_registry import SkillRegistry

__all__ = ['BaseAgent', 'SkillRegistry']