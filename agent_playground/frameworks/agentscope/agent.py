"""AgentScope agent adapter.

This module provides an adapter that wraps AgentScope agents
to conform to the base Agent protocol.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from agent_playground.frameworks.agentscope.config import AgentScopeConfig
from agent_playground.frameworks.base.agent import BaseAgent

if TYPE_CHECKING:
    pass

# Check if agentscope is installed
try:
    import agentscope  # noqa: F401

    AGENTSCOPE_AVAILABLE = True
except ImportError:
    AGENTSCOPE_AVAILABLE = False


class AgentScopeAgent(BaseAgent):
    """Adapter for AgentScope framework agents.

    AgentScope provides transparent multi-agent orchestration with
    support for various model backends and memory systems.

    Attributes:
        config: AgentScope configuration settings.
        _agent: The underlying AgentScope agent instance.

    Example:
        >>> config = AgentScopeConfig(model_name="gpt-4", model_type="openai")
        >>> agent = AgentScopeAgent(config)
        >>> response = agent.run("Hello, how are you?")
    """

    def __init__(
        self,
        config: AgentScopeConfig | None = None,
        name: str | None = None,
    ) -> None:
        """Initialize the AgentScope agent adapter.

        Args:
            config: AgentScope configuration. Uses defaults if not provided.
            name: Optional name for the agent.

        Raises:
            ImportError: If agentscope is not installed.
        """
        if not AGENTSCOPE_AVAILABLE:
            raise ImportError(
                "AgentScope is not installed. "
                "Install it with: uv sync --extra agentscope"
            )

        self.config = config or AgentScopeConfig()
        self._name = name or "agentscope-agent"
        self._agent: Any = None
        self._initialized = False

    @property
    def name(self) -> str:
        """Unique identifier for this agent."""
        return self._name

    def _initialize(self) -> None:
        """Initialize the underlying AgentScope agent (lazy initialization)."""
        if self._initialized:
            return

        # Import AgentScope components
        # Note: Actual imports depend on agentscope API
        # This is a placeholder for the actual implementation
        self._initialized = True

    def _run(self, input: str, **kwargs: Any) -> str:
        """Execute the agent synchronously using AgentScope.

        Args:
            input: The input string/prompt for the agent.
            **kwargs: Additional AgentScope-specific arguments.

        Returns:
            The agent's response as a string.
        """
        self._initialize()

        # Placeholder implementation
        # Actual implementation would use agentscope APIs
        if self._agent is None:
            return f"[AgentScope Agent '{self._name}' placeholder response to: {input}]"

        # Example of what actual implementation might look like:
        # from agentscope.agents import DialogAgent
        # response = self._agent(input)
        # return response.content

        return f"[AgentScope Agent '{self._name}' placeholder response to: {input}]"

    async def _arun(self, input: str, **kwargs: Any) -> str:
        """Execute the agent asynchronously using AgentScope.

        Args:
            input: The input string/prompt for the agent.
            **kwargs: Additional AgentScope-specific arguments.

        Returns:
            The agent's response as a string.
        """
        # AgentScope is primarily sync-based, so we delegate to sync
        return self._run(input, **kwargs)
