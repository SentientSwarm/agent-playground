"""ReAct agent example using LangGraph.

This module demonstrates a ReAct (Reasoning + Acting) agent pattern
using the LangGraph framework.
"""

from __future__ import annotations

from typing import Any

from agent_playground.frameworks.langgraph.agent import LangGraphAgent
from agent_playground.frameworks.langgraph.config import LangGraphConfig


class ReActAgent(LangGraphAgent):
    """A ReAct agent using LangGraph.

    This example demonstrates the ReAct pattern where the agent
    iteratively reasons about the task and takes actions using tools.

    The ReAct pattern follows the loop:
    1. Thought: Reason about what to do next
    2. Action: Choose and execute a tool
    3. Observation: Process the tool result
    4. Repeat until task is complete

    Example:
        >>> from agent_playground.frameworks.langgraph.examples import ReActAgent
        >>> agent = ReActAgent()
        >>> response = await agent.arun("What's the weather in Tokyo?")
    """

    def __init__(
        self,
        tools: list[Any] | None = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the ReAct agent.

        Args:
            tools: List of tools available to the agent.
            **kwargs: Additional configuration options passed to LangGraphConfig.
        """
        config = LangGraphConfig(**kwargs)
        super().__init__(config=config, name="react-agent")
        self._tools = tools or []

    async def _arun(self, input: str, **kwargs: Any) -> str:
        """Execute the ReAct loop.

        Args:
            input: The user's query or task.
            **kwargs: Additional options.

        Returns:
            The agent's final response.
        """
        # Delegate to parent implementation
        return await super()._arun(input, **kwargs)
