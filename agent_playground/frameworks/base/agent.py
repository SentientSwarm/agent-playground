"""Base Agent protocol for all framework implementations.

This module defines the common interface that all agent adapters must implement,
supporting both synchronous and asynchronous execution patterns.
"""

from __future__ import annotations

import asyncio
from abc import abstractmethod
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class Agent(Protocol):
    """Protocol defining the common interface for all agent implementations.

    Agents must implement both sync (`run`) and async (`arun`) methods.
    Framework adapters should implement their native method and provide
    a wrapper for the other:

    - Async-native frameworks (e.g., BeeAI): Implement `arun()` natively,
      wrap with `run()` using `asyncio.run()`.
    - Sync-native frameworks: Implement `run()` natively, wrap with `arun()`
      using a simple async wrapper.

    Example:
        >>> class MyAgent:
        ...     @property
        ...     def name(self) -> str:
        ...         return "my-agent"
        ...
        ...     def run(self, input: str, **kwargs: Any) -> str:
        ...         return f"Response to: {input}"
        ...
        ...     async def arun(self, input: str, **kwargs: Any) -> str:
        ...         return self.run(input, **kwargs)
        ...
        >>> agent = MyAgent()
        >>> isinstance(agent, Agent)
        True
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier for this agent."""
        ...

    @abstractmethod
    def run(self, input: str, **kwargs: Any) -> str:
        """Execute the agent synchronously.

        Args:
            input: The input string/prompt for the agent.
            **kwargs: Additional framework-specific arguments.

        Returns:
            The agent's response as a string.
        """
        ...

    @abstractmethod
    async def arun(self, input: str, **kwargs: Any) -> str:
        """Execute the agent asynchronously.

        Args:
            input: The input string/prompt for the agent.
            **kwargs: Additional framework-specific arguments.

        Returns:
            The agent's response as a string.
        """
        ...


class BaseAgent:
    """Base class providing default sync/async wrappers.

    Subclasses should override either `_run` (for sync-native frameworks)
    or `_arun` (for async-native frameworks). The other method will be
    automatically wrapped.

    Example:
        >>> class MySyncAgent(BaseAgent):
        ...     @property
        ...     def name(self) -> str:
        ...         return "sync-agent"
        ...
        ...     def _run(self, input: str, **kwargs: Any) -> str:
        ...         return f"Sync response to: {input}"
    """

    @property
    def name(self) -> str:
        """Unique identifier for this agent."""
        return self.__class__.__name__

    def _run(self, input: str, **kwargs: Any) -> str:
        """Internal sync implementation. Override for sync-native frameworks."""
        return asyncio.run(self._arun(input, **kwargs))

    async def _arun(self, input: str, **kwargs: Any) -> str:
        """Internal async implementation. Override for async-native frameworks."""
        return self._run(input, **kwargs)

    def run(self, input: str, **kwargs: Any) -> str:
        """Execute the agent synchronously."""
        return self._run(input, **kwargs)

    async def arun(self, input: str, **kwargs: Any) -> str:
        """Execute the agent asynchronously."""
        return await self._arun(input, **kwargs)
