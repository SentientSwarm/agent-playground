"""BeeAI framework configuration.

This module provides Pydantic-based configuration for BeeAI agents,
supporting environment variable loading with the BEEAI_ prefix.
"""

from __future__ import annotations

from typing import Literal

from pydantic import Field
from pydantic_settings import SettingsConfigDict

from agent_playground.frameworks.base.config import FrameworkConfig


class BeeAIConfig(FrameworkConfig):
    """Configuration for BeeAI framework agents.

    All settings can be loaded from environment variables with the
    BEEAI_ prefix (e.g., BEEAI_MODEL_NAME, BEEAI_BACKEND).

    Attributes:
        backend: The LLM backend provider (ollama, openai, watsonx).
        backend_url: URL for the backend service (if applicable).
        memory_type: Type of memory to use (in_memory, redis, file).
        enable_caching: Enable response caching for performance.
        system_prompt: Default system prompt for the agent.

    Example:
        >>> config = BeeAIConfig(
        ...     model_name="llama3.1",
        ...     backend="ollama",
        ...     backend_url="http://localhost:11434",
        ... )
    """

    model_config = SettingsConfigDict(
        env_prefix="BEEAI_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    backend: Literal["ollama", "openai", "watsonx", "anthropic"] = Field(
        default="openai",
        description="The LLM backend provider",
    )

    backend_url: str | None = Field(
        default=None,
        description="URL for the backend service (required for ollama)",
    )

    memory_type: Literal["in_memory", "redis", "file"] = Field(
        default="in_memory",
        description="Type of memory backend to use",
    )

    enable_caching: bool = Field(
        default=True,
        description="Enable response caching for performance",
    )

    system_prompt: str = Field(
        default="You are a helpful AI assistant.",
        description="Default system prompt for the agent",
    )
