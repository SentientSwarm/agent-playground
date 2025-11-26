"""Base protocols and abstractions for agent frameworks.

This module provides framework-agnostic protocols that all agent
implementations should follow, enabling cross-framework compatibility
and type checking.
"""

from agent_playground.frameworks.base.agent import Agent
from agent_playground.frameworks.base.config import FrameworkConfig
from agent_playground.frameworks.base.memory import Memory
from agent_playground.frameworks.base.tool import Tool

__all__ = [
    "Agent",
    "FrameworkConfig",
    "Memory",
    "Tool",
]
