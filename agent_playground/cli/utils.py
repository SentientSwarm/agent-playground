"""Shared utilities for the CLI."""

from __future__ import annotations

import asyncio
import sys
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from agent_playground.frameworks.base import Agent


def read_stdin() -> str | None:
    """Read input from stdin if available.

    Returns:
        String content from stdin, or None if stdin is a tty or empty.
    """
    if sys.stdin.isatty():
        return None
    content = sys.stdin.read().strip()
    return content or None


def run_sync(coro: Any) -> Any:
    """Run an async coroutine synchronously.

    Args:
        coro: The coroutine to run.

    Returns:
        The result of the coroutine.
    """
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    return loop.run_until_complete(coro)


def get_agent(framework: str, model: str | None = None) -> Agent:
    """Get an agent instance for a framework.

    Args:
        framework: Framework name (beeai, langgraph, openhands, agno).
        model: Optional model name to use.

    Returns:
        Agent instance.

    Raises:
        ValueError: If the framework is unknown.
        ImportError: If the framework is not installed.
    """
    if framework == "beeai":
        from agent_playground.frameworks.beeai import BeeAIConfig, get_agent_class

        config = BeeAIConfig()
        if model:
            config = BeeAIConfig(model_name=model)
        return get_agent_class()(config=config)

    elif framework == "langgraph":
        from agent_playground.frameworks.langgraph import (
            LangGraphConfig,
            get_agent_class,
        )

        config = LangGraphConfig()
        if model:
            config = LangGraphConfig(model_name=model)
        return get_agent_class()(config=config)

    elif framework == "openhands":
        from agent_playground.frameworks.openhands import (
            OpenHandsConfig,
            get_agent_class,
        )

        config = OpenHandsConfig()
        if model:
            config = OpenHandsConfig(model_name=model)
        return get_agent_class()(config=config)

    elif framework == "agno":
        from agent_playground.frameworks.agno import AgnoConfig, get_agent_class

        config = AgnoConfig()
        if model:
            config = AgnoConfig(model_name=model)
        return get_agent_class()(config=config)

    elif framework == "agentscope":
        from agent_playground.frameworks.agentscope import (
            AgentScopeConfig,
            get_agent_class,
        )

        config = AgentScopeConfig()
        if model:
            config = AgentScopeConfig(model_name=model)
        return get_agent_class()(config=config)

    else:
        from agent_playground.cli.config import SUPPORTED_FRAMEWORKS

        raise ValueError(
            f"Unknown framework '{framework}'. "
            f"Available frameworks: {', '.join(SUPPORTED_FRAMEWORKS)}"
        )


async def run_agent_async(agent: Agent, prompt: str) -> str:
    """Run an agent asynchronously.

    Args:
        agent: The agent instance to run.
        prompt: The input prompt.

    Returns:
        The agent's response.
    """
    return await agent.arun(prompt)


def run_agent(agent: Agent, prompt: str) -> str:
    """Run an agent synchronously.

    Args:
        agent: The agent instance to run.
        prompt: The input prompt.

    Returns:
        The agent's response.
    """
    return agent.run(prompt)
