"""LLM integration for code review.

This module provides integration with Claude (Anthropic) for powering
the code review agents.
"""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

from pydantic import Field
from pydantic_settings import BaseSettings

if TYPE_CHECKING:
    pass


class LLMConfig(BaseSettings):
    """Configuration for LLM integration."""

    model_config = {"env_prefix": "AGENT_"}

    anthropic_api_key: str | None = Field(
        default=None,
        description="Anthropic API key. Falls back to ANTHROPIC_API_KEY env var.",
    )

    model_name: str = Field(
        default="claude-sonnet-4-5-20250929",
        description="Model to use for code review.",
    )

    max_tokens: int = Field(
        default=4096,
        description="Maximum tokens in response.",
    )

    temperature: float = Field(
        default=0.0,
        description="Temperature for generation (0.0 for deterministic).",
    )

    def get_api_key(self) -> str:
        """Get the API key, checking multiple sources."""
        # Check configured key first
        if self.anthropic_api_key:
            return self.anthropic_api_key

        # Fall back to standard Anthropic env var
        key = os.environ.get("ANTHROPIC_API_KEY")
        if key:
            return key

        raise ValueError(
            "No Anthropic API key found. Set ANTHROPIC_API_KEY environment variable "
            "or pass --api-key to the command."
        )


class ClaudeLLM:
    """Claude LLM client for code review."""

    def __init__(self, config: LLMConfig | None = None) -> None:
        """Initialize the Claude client.

        Args:
            config: LLM configuration. Uses defaults if not provided.
        """
        self.config = config or LLMConfig()
        self._client: object | None = None

    @property
    def client(self) -> object:
        """Get the Anthropic client (lazy initialization)."""
        if self._client is None:
            from anthropic import Anthropic

            self._client = Anthropic(api_key=self.config.get_api_key())
        return self._client

    async def call(self, system_prompt: str, user_message: str) -> str:
        """Call Claude with the given prompts.

        Args:
            system_prompt: The system prompt.
            user_message: The user message.

        Returns:
            The model's response text.
        """
        # Use sync client in async context (Anthropic SDK handles this)
        response = self.client.messages.create(  # type: ignore[attr-defined]
            model=self.config.model_name,
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )

        # Extract text from response
        if response.content and len(response.content) > 0:
            return response.content[0].text  # type: ignore[no-any-return]

        return ""

    def call_sync(self, system_prompt: str, user_message: str) -> str:
        """Call Claude synchronously.

        Args:
            system_prompt: The system prompt.
            user_message: The user message.

        Returns:
            The model's response text.
        """
        response = self.client.messages.create(  # type: ignore[attr-defined]
            model=self.config.model_name,
            max_tokens=self.config.max_tokens,
            temperature=self.config.temperature,
            system=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        )

        if response.content and len(response.content) > 0:
            return response.content[0].text  # type: ignore[no-any-return]

        return ""


def create_claude_caller(
    api_key: str | None = None,
    model: str = "claude-sonnet-4-5-20250929",
) -> ClaudeLLM:
    """Create a Claude LLM caller.

    Args:
        api_key: Optional API key. Uses environment variable if not provided.
        model: Model to use.

    Returns:
        Configured Claude LLM instance.
    """
    config = LLMConfig(
        anthropic_api_key=api_key,
        model_name=model,
    )
    return ClaudeLLM(config)
