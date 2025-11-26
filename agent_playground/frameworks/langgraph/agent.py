"""LangGraph agent adapter.

This module provides an adapter that wraps LangGraph agents
to conform to the base Agent protocol.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from agent_playground.frameworks.base.agent import BaseAgent
from agent_playground.frameworks.langgraph.config import LangGraphConfig

if TYPE_CHECKING:
    pass

# Check if langgraph is installed
try:
    import langgraph  # noqa: F401

    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False


class LangGraphAgent(BaseAgent):
    """Adapter for LangGraph framework agents.

    LangGraph supports both sync and async execution, but async is preferred
    for better performance. This adapter implements `_arun` natively.

    Attributes:
        config: LangGraph configuration settings.
        _graph: The underlying LangGraph compiled graph.

    Example:
        >>> config = LangGraphConfig(model_name="gpt-4", llm_provider="openai")
        >>> agent = LangGraphAgent(config)
        >>> response = await agent.arun("What is the weather today?")
    """

    def __init__(
        self,
        config: LangGraphConfig | None = None,
        name: str | None = None,
    ) -> None:
        """Initialize the LangGraph agent adapter.

        Args:
            config: LangGraph configuration. Uses defaults if not provided.
            name: Optional name for the agent.

        Raises:
            ImportError: If langgraph is not installed.
        """
        if not LANGGRAPH_AVAILABLE:
            raise ImportError(
                "LangGraph is not installed. "
                "Install it with: uv pip install agent-playground[langgraph]"
            )

        self.config = config or LangGraphConfig()
        self._name = name or "langgraph-agent"
        self._graph: Any = None
        self._initialized = False

    @property
    def name(self) -> str:
        """Unique identifier for this agent."""
        return self._name

    async def _initialize(self) -> None:
        """Initialize the underlying LangGraph graph (lazy initialization)."""
        if self._initialized:
            return

        # Import LangGraph components
        # Note: Actual imports depend on langgraph API
        # This is a placeholder for the actual implementation
        self._initialized = True

    async def _arun(self, input: str, **kwargs: Any) -> str:
        """Execute the agent asynchronously using LangGraph.

        Args:
            input: The input string/prompt for the agent.
            **kwargs: Additional LangGraph-specific arguments.

        Returns:
            The agent's response as a string.
        """
        await self._initialize()

        # Placeholder implementation
        # Actual implementation would use langgraph APIs
        if self._graph is None:
            return f"[LangGraph Agent '{self._name}' placeholder response to: {input}]"

        # Example of what actual implementation might look like:
        # config = {"configurable": {"thread_id": self.config.thread_id}}
        # result = await self._graph.ainvoke({"messages": [("user", input)]}, config)
        # return result["messages"][-1].content

        return f"[LangGraph Agent '{self._name}' placeholder response to: {input}]"
