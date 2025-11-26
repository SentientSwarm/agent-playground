"""Base Tool protocol for agent tools.

This module defines the common interface for tools that agents can use
to interact with external systems, APIs, or perform specific actions.
"""

from __future__ import annotations

from abc import abstractmethod
from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class Tool(Protocol):
    """Protocol defining the common interface for agent tools.

    Tools provide capabilities that agents can invoke to perform actions
    like web searches, code execution, file operations, etc.

    Example:
        >>> class CalculatorTool:
        ...     @property
        ...     def name(self) -> str:
        ...         return "calculator"
        ...
        ...     @property
        ...     def description(self) -> str:
        ...         return "Performs basic arithmetic operations"
        ...
        ...     async def execute(self, expression: str, **kwargs: Any) -> str:
        ...         return str(eval(expression))  # Simplified example
        ...
        >>> tool = CalculatorTool()
        >>> isinstance(tool, Tool)
        True
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier for this tool."""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """Human-readable description of what this tool does.

        This description is typically provided to the LLM to help it
        decide when to use this tool.
        """
        ...

    @abstractmethod
    async def execute(self, **kwargs: Any) -> str:
        """Execute the tool with the given arguments.

        Args:
            **kwargs: Tool-specific arguments.

        Returns:
            The tool's output as a string.
        """
        ...


class BaseTool:
    """Base class providing common tool functionality.

    Subclasses should override `name`, `description`, and `_execute`.

    Example:
        >>> class MyTool(BaseTool):
        ...     @property
        ...     def name(self) -> str:
        ...         return "my-tool"
        ...
        ...     @property
        ...     def description(self) -> str:
        ...         return "Does something useful"
        ...
        ...     async def _execute(self, **kwargs: Any) -> str:
        ...         return "Tool result"
    """

    @property
    def name(self) -> str:
        """Unique identifier for this tool."""
        return self.__class__.__name__

    @property
    def description(self) -> str:
        """Human-readable description of what this tool does."""
        return self.__doc__ or "No description available"

    async def _execute(self, **kwargs: Any) -> str:
        """Internal execution method. Override in subclasses."""
        raise NotImplementedError("Subclasses must implement _execute")

    async def execute(self, **kwargs: Any) -> str:
        """Execute the tool with the given arguments."""
        return await self._execute(**kwargs)
