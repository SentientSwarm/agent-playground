"""Agno agent adapter.

This module provides an adapter that wraps Agno agents
to conform to the base Agent protocol.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from agent_playground.frameworks.agno.config import AgnoConfig
from agent_playground.frameworks.base.agent import BaseAgent

if TYPE_CHECKING:
    pass

# Check if agno is installed
try:
    import agno  # noqa: F401

    AGNO_AVAILABLE = True
except ImportError:
    AGNO_AVAILABLE = False


class AgnoAgent(BaseAgent):
    """Adapter for Agno framework agents.

    Agno is a lightweight framework that supports both sync and async
    execution. This adapter implements both patterns natively.

    Attributes:
        config: Agno configuration settings.
        _agent: The underlying Agno agent instance.

    Example:
        >>> config = AgnoConfig(model_name="gpt-4", provider="openai")
        >>> agent = AgnoAgent(config)
        >>> response = await agent.arun("Hello, how are you?")
    """

    def __init__(
        self,
        config: AgnoConfig | None = None,
        name: str | None = None,
    ) -> None:
        """Initialize the Agno agent adapter.

        Args:
            config: Agno configuration. Uses defaults if not provided.
            name: Optional name for the agent.

        Raises:
            ImportError: If agno is not installed.
        """
        if not AGNO_AVAILABLE:
            raise ImportError(
                "Agno is not installed. "
                "Install it with: uv pip install agent-playground[agno]"
            )

        self.config = config or AgnoConfig()
        self._name = name or "agno-agent"
        self._agent: Any = None
        self._initialized = False

    @property
    def name(self) -> str:
        """Unique identifier for this agent."""
        return self._name

    async def _initialize(self) -> None:
        """Initialize the underlying Agno agent (lazy initialization)."""
        if self._initialized:
            return

        # Import Agno components
        # Note: Actual imports depend on agno API
        # This is a placeholder for the actual implementation
        self._initialized = True

    async def _arun(self, input: str, **kwargs: Any) -> str:
        """Execute the agent asynchronously using Agno.

        Args:
            input: The input string/prompt for the agent.
            **kwargs: Additional Agno-specific arguments.

        Returns:
            The agent's response as a string.
        """
        await self._initialize()

        # Placeholder implementation
        # Actual implementation would use agno APIs
        if self._agent is None:
            return f"[Agno Agent '{self._name}' placeholder response to: {input}]"

        # Example of what actual implementation might look like:
        # response = await self._agent.run(input, **kwargs)
        # return response.content

        return f"[Agno Agent '{self._name}' placeholder response to: {input}]"
