"""LangGraph framework configuration.

This module provides Pydantic-based configuration for LangGraph agents,
supporting environment variable loading with the LANGGRAPH_ prefix.
"""

from __future__ import annotations

from typing import Literal

from pydantic import Field
from pydantic_settings import SettingsConfigDict

from agent_playground.frameworks.base.config import FrameworkConfig


class LangGraphConfig(FrameworkConfig):
    """Configuration for LangGraph framework agents.

    All settings can be loaded from environment variables with the
    LANGGRAPH_ prefix (e.g., LANGGRAPH_MODEL_NAME, LANGGRAPH_CHECKPOINT_TYPE).

    Attributes:
        llm_provider: The LLM provider (openai, anthropic, etc.).
        checkpoint_type: Type of checkpointing for state persistence.
        recursion_limit: Maximum recursion depth for graph execution.
        interrupt_before: Node names to interrupt before (for human-in-the-loop).
        interrupt_after: Node names to interrupt after.

    Example:
        >>> config = LangGraphConfig(
        ...     model_name="gpt-4",
        ...     llm_provider="openai",
        ...     checkpoint_type="memory",
        ... )
    """

    model_config = SettingsConfigDict(
        env_prefix="LANGGRAPH_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_provider: Literal["openai", "anthropic", "google", "azure"] = Field(
        default="openai",
        description="The LLM provider to use",
    )

    checkpoint_type: Literal["memory", "sqlite", "postgres"] = Field(
        default="memory",
        description="Type of checkpointing for state persistence",
    )

    checkpoint_path: str | None = Field(
        default=None,
        description="Path for checkpoint storage (for sqlite)",
    )

    recursion_limit: int = Field(
        default=25,
        ge=1,
        description="Maximum recursion depth for graph execution",
    )

    interrupt_before: list[str] = Field(
        default_factory=list,
        description="Node names to interrupt before (for human-in-the-loop)",
    )

    interrupt_after: list[str] = Field(
        default_factory=list,
        description="Node names to interrupt after",
    )

    thread_id: str | None = Field(
        default=None,
        description="Thread ID for conversation persistence",
    )
