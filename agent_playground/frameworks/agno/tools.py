"""Agno tool adapters.

This module provides adapters for creating Agno-compatible tools
that conform to the base Tool protocol.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from agent_playground.frameworks.base.tool import BaseTool


class AgnoTool(BaseTool):
    """Adapter for creating Agno-compatible tools.

    This class wraps a callable function as an Agno tool, providing
    the necessary metadata for the framework.

    Attributes:
        _name: The tool's unique identifier.
        _description: Human-readable description.
        _func: The underlying function to execute.

    Example:
        >>> def calculate(expression: str) -> str:
        ...     return str(eval(expression))
        ...
        >>> tool = AgnoTool(
        ...     name="calculator",
        ...     description="Evaluate mathematical expressions",
        ...     func=calculate,
        ... )
        >>> result = await tool.execute(expression="2 + 2")
    """

    def __init__(
        self,
        name: str,
        description: str,
        func: Callable[..., Any],
    ) -> None:
        """Initialize the Agno tool adapter.

        Args:
            name: Unique identifier for the tool.
            description: Human-readable description of the tool.
            func: The function to execute (can be sync or async).
        """
        self._name = name
        self._description = description
        self._func = func

    @property
    def name(self) -> str:
        """Unique identifier for this tool."""
        return self._name

    @property
    def description(self) -> str:
        """Human-readable description of what this tool does."""
        return self._description

    async def _execute(self, **kwargs: Any) -> str:
        """Execute the underlying function.

        Args:
            **kwargs: Arguments to pass to the function.

        Returns:
            The function's result as a string.
        """
        import asyncio
        import inspect

        if inspect.iscoroutinefunction(self._func):
            result = await self._func(**kwargs)
        else:
            # Run sync function in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, lambda: self._func(**kwargs))

        return str(result)
