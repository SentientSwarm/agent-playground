"""Agno framework configuration.

This module provides Pydantic-based configuration for Agno agents,
supporting environment variable loading with the AGNO_ prefix.
"""

from __future__ import annotations

from typing import Literal

from pydantic import Field
from pydantic_settings import SettingsConfigDict

from agent_playground.frameworks.base.config import FrameworkConfig


class AgnoConfig(FrameworkConfig):
    """Configuration for Agno framework agents.

    All settings can be loaded from environment variables with the
    AGNO_ prefix (e.g., AGNO_MODEL_NAME, AGNO_PROVIDER).

    Attributes:
        provider: The LLM provider (openai, anthropic, etc.).
        api_key_env: Environment variable name for the API key.
        streaming: Enable streaming responses.
        structured_output: Enable structured output parsing.
        retry_attempts: Number of retry attempts for failed requests.

    Example:
        >>> config = AgnoConfig(
        ...     model_name="gpt-4",
        ...     provider="openai",
        ...     streaming=True,
        ... )
    """

    model_config = SettingsConfigDict(
        env_prefix="AGNO_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    provider: Literal["openai", "anthropic", "google", "groq", "ollama"] = Field(
        default="openai",
        description="The LLM provider to use",
    )

    api_key_env: str = Field(
        default="OPENAI_API_KEY",
        description="Environment variable name for the API key",
    )

    streaming: bool = Field(
        default=False,
        description="Enable streaming responses",
    )

    structured_output: bool = Field(
        default=False,
        description="Enable structured output parsing",
    )

    retry_attempts: int = Field(
        default=3,
        ge=0,
        description="Number of retry attempts for failed requests",
    )

    system_prompt: str = Field(
        default="You are a helpful AI assistant.",
        description="Default system prompt for the agent",
    )
