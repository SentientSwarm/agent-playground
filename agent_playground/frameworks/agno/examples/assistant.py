"""Assistant agent example using Agno.

This module demonstrates a simple assistant agent using the Agno framework.
"""

from __future__ import annotations

from typing import Any

from agent_playground.frameworks.agno.agent import AgnoAgent
from agent_playground.frameworks.agno.config import AgnoConfig


class AssistantAgent(AgnoAgent):
    """A simple assistant agent using Agno.

    This example demonstrates basic assistant functionality with
    configurable system prompts and optional streaming.

    Example:
        >>> from agent_playground.frameworks.agno.examples import AssistantAgent
        >>> agent = AssistantAgent(streaming=True)
        >>> response = await agent.arun("Explain quantum computing simply")
    """

    def __init__(
        self,
        system_prompt: str | None = None,
        streaming: bool = False,
        **kwargs: Any,
    ) -> None:
        """Initialize the assistant agent.

        Args:
            system_prompt: Custom system prompt.
            streaming: Enable streaming responses.
            **kwargs: Additional configuration options passed to AgnoConfig.
        """
        config = AgnoConfig(
            system_prompt=system_prompt
            or "You are a knowledgeable and helpful assistant.",
            streaming=streaming,
            **kwargs,
        )
        super().__init__(config=config, name="assistant-agent")

    async def _arun(self, input: str, **kwargs: Any) -> str:
        """Process a query and return a response.

        Args:
            input: The user's query.
            **kwargs: Additional options.

        Returns:
            The assistant's response.
        """
        # Delegate to parent implementation
        return await super()._arun(input, **kwargs)
