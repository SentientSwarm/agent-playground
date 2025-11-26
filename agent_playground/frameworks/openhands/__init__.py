"""OpenHands framework adapter.

OpenHands is an autonomous software development agent framework
that can write, test, and debug code.

Install with: uv pip install agent-playground[openhands]

See: https://github.com/All-Hands-AI/OpenHands
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from agent_playground.frameworks.openhands.config import OpenHandsConfig

if TYPE_CHECKING:
    from agent_playground.frameworks.openhands.agent import OpenHandsAgent


def get_agent_class() -> type[OpenHandsAgent]:
    """Get the OpenHandsAgent class (lazy import to avoid dependency errors)."""
    from agent_playground.frameworks.openhands.agent import OpenHandsAgent

    return OpenHandsAgent


__all__ = [
    "OpenHandsConfig",
    "get_agent_class",
]
