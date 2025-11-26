"""Simple chat agent example using BeeAI.

This module demonstrates a basic conversational agent using the BeeAI framework.
"""

from __future__ import annotations

from typing import Any

from agent_playground.frameworks.beeai.agent import BeeAIAgent
from agent_playground.frameworks.beeai.config import BeeAIConfig


class SimpleChatAgent(BeeAIAgent):
    """A simple conversational agent using BeeAI.

    This example demonstrates basic chat functionality with configurable
    system prompts and conversation memory.

    Example:
        >>> from agent_playground.frameworks.beeai.examples import SimpleChatAgent
        >>> agent = SimpleChatAgent()
        >>> response = await agent.arun("Hello! What can you help me with?")
    """

    def __init__(
        self,
        system_prompt: str | None = None,
        **kwargs: Any,
    ) -> None:
        """Initialize the simple chat agent.

        Args:
            system_prompt: Custom system prompt (uses default if not provided).
            **kwargs: Additional configuration options passed to BeeAIConfig.
        """
        config = BeeAIConfig(
            system_prompt=system_prompt
            or "You are a helpful and friendly AI assistant.",
            **kwargs,
        )
        super().__init__(config=config, name="simple-chat-agent")

    async def _arun(self, input: str, **kwargs: Any) -> str:
        """Process a chat message and return a response.

        Args:
            input: The user's message.
            **kwargs: Additional options.

        Returns:
            The agent's response.
        """
        # Delegate to parent implementation
        return await super()._arun(input, **kwargs)
