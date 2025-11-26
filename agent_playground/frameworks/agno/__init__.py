"""Agno framework adapter.

Agno is a lightweight, fast agent framework designed for simplicity
and ease of use.

Install with: uv pip install agent-playground[agno]

See: https://github.com/agno-agi/agno
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from agent_playground.frameworks.agno.config import AgnoConfig

if TYPE_CHECKING:
    from agent_playground.frameworks.agno.agent import AgnoAgent
    from agent_playground.frameworks.agno.tools import AgnoTool


def get_agent_class() -> type[AgnoAgent]:
    """Get the AgnoAgent class (lazy import to avoid dependency errors)."""
    from agent_playground.frameworks.agno.agent import AgnoAgent

    return AgnoAgent


def get_tool_class() -> type[AgnoTool]:
    """Get the AgnoTool class (lazy import to avoid dependency errors)."""
    from agent_playground.frameworks.agno.tools import AgnoTool

    return AgnoTool


__all__ = [
    "AgnoConfig",
    "get_agent_class",
    "get_tool_class",
]
