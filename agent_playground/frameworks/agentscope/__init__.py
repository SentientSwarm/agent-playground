"""AgentScope framework adapter.

AgentScope is a flexible multi-agent platform that is transparent,
supports realtime steering, and is model-agnostic.

Install with: uv sync --extra agentscope

See: https://github.com/modelscope/agentscope
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from agent_playground.frameworks.agentscope.config import AgentScopeConfig

if TYPE_CHECKING:
    from agent_playground.frameworks.agentscope.agent import AgentScopeAgent


def get_agent_class() -> type[AgentScopeAgent]:
    """Get the AgentScopeAgent class (lazy import to avoid dependency errors)."""
    from agent_playground.frameworks.agentscope.agent import AgentScopeAgent

    return AgentScopeAgent


__all__ = [
    "AgentScopeConfig",
    "get_agent_class",
]
