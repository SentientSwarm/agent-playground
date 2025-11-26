"""BeeAI framework adapter.

BeeAI is a multi-agent orchestration framework with workflows, tools,
RAG, and multi-protocol serving (A2A, MCP).

Install with: uv pip install agent-playground[beeai]

See: https://github.com/i-am-bee/beeai-framework
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from agent_playground.frameworks.beeai.config import BeeAIConfig

if TYPE_CHECKING:
    from agent_playground.frameworks.beeai.agent import BeeAIAgent
    from agent_playground.frameworks.beeai.tools import BeeAITool


def get_agent_class() -> type[BeeAIAgent]:
    """Get the BeeAIAgent class (lazy import to avoid dependency errors)."""
    from agent_playground.frameworks.beeai.agent import BeeAIAgent

    return BeeAIAgent


def get_tool_class() -> type[BeeAITool]:
    """Get the BeeAITool class (lazy import to avoid dependency errors)."""
    from agent_playground.frameworks.beeai.tools import BeeAITool

    return BeeAITool


__all__ = [
    "BeeAIConfig",
    "get_agent_class",
    "get_tool_class",
]
