"""LangGraph framework adapter.

LangGraph provides stateful agent workflows with graph-based orchestration,
built on top of LangChain.

Install with: uv pip install agent-playground[langgraph]

See: https://github.com/langchain-ai/langgraph
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from agent_playground.frameworks.langgraph.config import LangGraphConfig

if TYPE_CHECKING:
    from agent_playground.frameworks.langgraph.agent import LangGraphAgent
    from agent_playground.frameworks.langgraph.tools import LangGraphTool


def get_agent_class() -> type[LangGraphAgent]:
    """Get the LangGraphAgent class (lazy import to avoid dependency errors)."""
    from agent_playground.frameworks.langgraph.agent import LangGraphAgent

    return LangGraphAgent


def get_tool_class() -> type[LangGraphTool]:
    """Get the LangGraphTool class (lazy import to avoid dependency errors)."""
    from agent_playground.frameworks.langgraph.tools import LangGraphTool

    return LangGraphTool


__all__ = [
    "LangGraphConfig",
    "get_agent_class",
    "get_tool_class",
]
