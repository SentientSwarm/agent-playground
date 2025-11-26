"""BeeAI agent adapter.

This module provides an adapter that wraps BeeAI framework agents
to conform to the base Agent protocol.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from agent_playground.frameworks.base.agent import BaseAgent
from agent_playground.frameworks.beeai.config import BeeAIConfig

if TYPE_CHECKING:
    pass

# Check if beeai is installed
try:
    import beeai_framework  # noqa: F401

    BEEAI_AVAILABLE = True
except ImportError:
    BEEAI_AVAILABLE = False


class BeeAIAgent(BaseAgent):
    """Adapter for BeeAI framework agents.

    BeeAI is natively async, so this adapter implements `_arun` natively
    and provides a sync wrapper via `_run`.

    Attributes:
        config: BeeAI configuration settings.
        _agent: The underlying BeeAI agent instance.

    Example:
        >>> config = BeeAIConfig(model_name="gpt-4", backend="openai")
        >>> agent = BeeAIAgent(config)
        >>> response = await agent.arun("Hello, how are you?")
    """

    def __init__(
        self,
        config: BeeAIConfig | None = None,
        name: str | None = None,
    ) -> None:
        """Initialize the BeeAI agent adapter.

        Args:
            config: BeeAI configuration. Uses defaults if not provided.
            name: Optional name for the agent.

        Raises:
            ImportError: If beeai-framework is not installed.
        """
        if not BEEAI_AVAILABLE:
            raise ImportError(
                "BeeAI framework is not installed. "
                "Install it with: uv pip install agent-playground[beeai]"
            )

        self.config = config or BeeAIConfig()
        self._name = name or "beeai-agent"
        self._agent: Any = None
        self._initialized = False

    @property
    def name(self) -> str:
        """Unique identifier for this agent."""
        return self._name

    async def _initialize(self) -> None:
        """Initialize the underlying BeeAI agent (lazy initialization)."""
        if self._initialized:
            return

        # Import BeeAI components
        # Note: Actual imports depend on beeai-framework API
        # This is a placeholder for the actual implementation
        self._initialized = True

    async def _arun(self, input: str, **kwargs: Any) -> str:
        """Execute the agent asynchronously using BeeAI.

        Args:
            input: The input string/prompt for the agent.
            **kwargs: Additional BeeAI-specific arguments.

        Returns:
            The agent's response as a string.
        """
        await self._initialize()

        # Placeholder implementation
        # Actual implementation would use beeai_framework APIs
        if self._agent is None:
            return f"[BeeAI Agent '{self._name}' placeholder response to: {input}]"

        # Example of what actual implementation might look like:
        # response = await self._agent.run(input, **kwargs)
        # return response.text

        return f"[BeeAI Agent '{self._name}' placeholder response to: {input}]"
