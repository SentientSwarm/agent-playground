"""LangGraph tool adapters.

This module provides adapters for creating LangGraph-compatible tools
that conform to the base Tool protocol.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from agent_playground.frameworks.base.tool import BaseTool


class LangGraphTool(BaseTool):
    """Adapter for creating LangGraph-compatible tools.

    This class wraps a callable function as a LangGraph tool, providing
    the necessary metadata for the framework. LangGraph tools are typically
    used with the LangChain tool decorator pattern.

    Attributes:
        _name: The tool's unique identifier.
        _description: Human-readable description.
        _func: The underlying function to execute.

    Example:
        >>> async def get_weather(location: str) -> str:
        ...     return f"Weather in {location}: Sunny, 72F"
        ...
        >>> tool = LangGraphTool(
        ...     name="get_weather",
        ...     description="Get the current weather for a location",
        ...     func=get_weather,
        ... )
        >>> result = await tool.execute(location="San Francisco")
    """

    def __init__(
        self,
        name: str,
        description: str,
        func: Callable[..., Any],
    ) -> None:
        """Initialize the LangGraph tool adapter.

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

    def to_langchain_tool(self) -> Any:
        """Convert to a LangChain-compatible tool.

        Returns:
            A LangChain Tool instance.

        Raises:
            ImportError: If langchain-core is not installed.
        """
        try:
            from langchain_core.tools import StructuredTool
        except ImportError as e:
            raise ImportError(
                "langchain-core is required for LangChain tool conversion. "
                "Install it with: uv pip install agent-playground[langgraph]"
            ) from e

        return StructuredTool.from_function(
            func=self._func,
            name=self._name,
            description=self._description,
        )
